<?php
require __DIR__ . '/config.php'; require_login();
$action=(string)($_GET['action'] ?? $_POST['action'] ?? '');
$table=(string)($_GET['table'] ?? $_POST['table'] ?? '');
if (!allowed_table($table) && $action !== 'archive_list') json_response(['success'=>false,'message'=>'Tabel tidak valid.'],422);

if ($action==='list') {
    $sql = "
        SELECT
            d.*,

            (
                SELECT COUNT(*)
                FROM used_data u
                WHERE u.data_table = ?
                AND u.data_id = d.id
            ) AS total_count,

            (
                SELECT MAX(u.used_at)
                FROM used_data u
                WHERE u.data_table = ?
                AND u.data_id = d.id
            ) AS last_used,

            CASE
                WHEN EXISTS (
                    SELECT 1
                    FROM used_data u
                    WHERE u.data_table = ?
                    AND u.data_id = d.id
                    AND u.used_at >= NOW() - INTERVAL 7 DAY
                )
                THEN 1
                ELSE 0
            END AS is_frozen

        FROM `$table` d

        ORDER BY
            is_frozen ASC,
            total_count ASC,
            d.shuffle_order ASC,
            d.id ASC
    ";

    $stmt = $conn->prepare($sql);
    $stmt->bind_param("sss", $table, $table, $table);
    $stmt->execute();

    $result = $stmt->get_result();
    $rows = [];

    while ($row = $result->fetch_assoc()) {
        $rows[] = $row;
    }

    json_response([
        'success' => true,
        'rows' => $rows
    ]);
}
if ($action==='edit' && $_SERVER['REQUEST_METHOD']==='POST') {
    $old=(int)($_POST['old_id']??0); $new=(int)($_POST['id']??0);
    $nama=trim((string)($_POST['nama']??'')); $nik=trim((string)($_POST['nik']??''));
    $tempat=trim((string)($_POST['tempat_lahir']??'')); $tanggal=trim((string)($_POST['tanggal_lahir']??''));
    if(!$old||!$new||$nama===''||$nik==='') json_response(['success'=>false,'message'=>'ID, nama, dan NIK wajib diisi.'],422);
    $check=$conn->prepare("SELECT id FROM `$table` WHERE (id=? OR nik=?) AND id<>? LIMIT 1");
    $check->bind_param('isi',$new,$nik,$old); $check->execute();
    if($check->get_result()->num_rows) json_response(['success'=>false,'message'=>'ID atau NIK sudah digunakan oleh data lain.'],409);
    $date=$tanggal!==''?$tanggal:null;
    $stmt=$conn->prepare("UPDATE `$table` SET id=?,nama=?,nik=?,tempat_lahir=?,tanggal_lahir=? WHERE id=?");
    $stmt->bind_param('issssi',$new,$nama,$nik,$tempat,$date,$old); $stmt->execute();
    if(!$stmt->affected_rows && $old!==$new) json_response(['success'=>false,'message'=>'Data tidak ditemukan atau tidak berubah.'],404);
    json_response(['success'=>true,'message'=>'Data berhasil diperbarui.']);
}

if ($action === 'delete' && $_SERVER['REQUEST_METHOD'] === 'POST') {

    $id = (int)($_POST['id'] ?? 0);
    $reason = trim((string)($_POST['reason'] ?? ''));
    $password = (string)($_POST['password'] ?? '');

    $allowedReasons = [
        'Pelanggan tidak terdaftar',
        'Pelanggan meninggal',
        'Pelanggan merupakan UMKM',
        'Pelanggan harus update data',
        'Pelanggan masih dibawah umur',
        'Pelanggan melewati batas umur'
    ];

    if (!$id || !in_array($reason, $allowedReasons, true) || $password === '') {
        json_response([
            'success' => false,
            'message' => 'Lengkapi alasan dan password penghapusan.'
        ], 422);
    }

    try {

        $conn->begin_transaction();

        // Verifikasi password user yang sedang login
        $uid = current_user_id();

        $auth = $conn->prepare(
            "SELECT password_hash FROM users WHERE id=? LIMIT 1"
        );

        $auth->bind_param('i', $uid);
        $auth->execute();

        $user = $auth->get_result()->fetch_assoc();

        if (!$user || !password_verify($password, $user['password_hash'])) {
            $conn->rollback();

            json_response([
                'success' => false,
                'message' => 'Password yang Anda masukkan salah.'
            ], 403);
        }

        // Ambil data lengkap sebelum dihapus
        $q = $conn->prepare(
            "SELECT id,nama,nik,tempat_lahir,tanggal_lahir
             FROM `$table`
             WHERE id=?
             FOR UPDATE"
        );

        $q->bind_param('i', $id);
        $q->execute();

        $r = $q->get_result()->fetch_assoc();

        if (!$r) {
            $conn->rollback();

            json_response([
                'success' => false,
                'message' => 'Data tidak ditemukan.'
            ], 404);
        }

        // Simpan snapshot ke data_deleted
        $userName = current_user_name();
        $date = $r['tanggal_lahir'] ?: null;

        $ins = $conn->prepare(
            "INSERT INTO data_deleted
            (
                source_table,
                source_id,
                nama,
                nik,
                tempat_lahir,
                tanggal_lahir,
                deletion_reason,
                deleted_by,
                deleted_by_name
            )
            VALUES (?,?,?,?,?,?,?,?,?)"
        );

        $ins->bind_param(
            'sisssssis',
            $table,
            $id,
            $r['nama'],
            $r['nik'],
            $r['tempat_lahir'],
            $date,
            $reason,
            $uid,
            $userName
        );

        $ins->execute();

        // Hapus data utama setelah snapshot berhasil
        $del = $conn->prepare(
            "DELETE FROM `$table` WHERE id=?"
        );

        $del->bind_param('i', $id);
        $del->execute();

        if ($del->affected_rows !== 1) {
            throw new Exception('Data gagal dihapus.');
        }

        $conn->commit();

        json_response([
            'success' => true,
            'message' => 'Data berhasil dihapus dan dicatat ke riwayat penghapusan.'
        ]);

    } catch (Throwable $e) {

        $conn->rollback();

        error_log($e->getMessage());

        json_response([
            'success' => false,
            'message' => 'Penghapusan gagal. Data tidak dihapus.'
        ], 500);
    }
}

if ($action === 'down' && $_SERVER['REQUEST_METHOD'] === 'POST') {

    $id = (int)($_POST['id'] ?? 0);

    try {
        $conn->begin_transaction();

        // Ambil dan kunci data
        $q = $conn->prepare("
            SELECT id, nama, nik
            FROM `$table`
            WHERE id = ?
            FOR UPDATE
        ");

        $q->bind_param('i', $id);
        $q->execute();

        $row = $q->get_result()->fetch_assoc();

        if (!$row) {
            $conn->rollback();

            json_response([
                'success' => false,
                'message' => 'Data tidak ditemukan.'
            ], 404);
        }

        // Periksa apakah data digunakan dalam 7 hari terakhir
        $check = $conn->prepare("
            SELECT EXISTS (
                SELECT 1
                FROM used_data
                WHERE data_table = ?
                  AND data_id = ?
                  AND used_at >= NOW() - INTERVAL 7 DAY
            ) AS is_frozen
        ");

        $check->bind_param('si', $table, $id);
        $check->execute();

        $frozen = (int)$check->get_result()
            ->fetch_assoc()['is_frozen'];

        if ($frozen === 1) {
            $conn->rollback();

            json_response([
                'success' => false,
                'message' => 'Data masih dalam masa freeze 7 hari.'
            ], 409);
        }

        // Tentukan posisi paling bawah
        $max = $conn->query("
            SELECT COALESCE(MAX(shuffle_order), 0) + 1 AS next_order
            FROM `$table`
        ")->fetch_assoc();

        $order = (int)$max['next_order'];

        $up = $conn->prepare("
            UPDATE `$table`
            SET shuffle_order = ?
            WHERE id = ?
        ");

        $up->bind_param('ii', $order, $id);
        $up->execute();

        // Catat penggunaan data
        $uid = current_user_id();

        $log = $conn->prepare("
            INSERT INTO used_data
            (
                data_table,
                data_id,
                nama_snapshot,
                nik_snapshot,
                user_id
            )
            VALUES (?, ?, ?, ?, ?)
        ");

        $log->bind_param(
            'sissi',
            $table,
            $id,
            $row['nama'],
            $row['nik'],
            $uid
        );

        $log->execute();

        $conn->commit();

        json_response([
            'success' => true,
            'message' => 'Data berhasil digunakan dan dipindahkan ke bawah.'
        ]);

    } catch (Throwable $e) {

        $conn->rollback();

        error_log($e->getMessage());

        json_response([
            'success' => false,
            'message' => 'Gagal mencatat penggunaan data.'
        ], 500);
    }
}
if ($action==='archive' && $_SERVER['REQUEST_METHOD']==='POST') {
    $id=(int)($_POST['id']??0);
    try {
      $conn->begin_transaction();
      $q=$conn->prepare("SELECT id,nama,nik,tempat_lahir,tanggal_lahir,gender,alamat FROM `$table` WHERE id=? FOR UPDATE"); $q->bind_param('i',$id); $q->execute(); $r=$q->get_result()->fetch_assoc();
      if(!$r) { $conn->rollback(); json_response(['success'=>false,'message'=>'Data tidak ditemukan.'],404); }
      $c=$conn->prepare("SELECT COUNT(*) total FROM used_data WHERE data_table=? AND data_id=?"); $c->bind_param('si',$table,$id); $c->execute(); $total=(int)$c->get_result()->fetch_assoc()['total'];
      $uid=current_user_id(); $date=$r['tanggal_lahir']?:null;
      $ins=$conn->prepare("INSERT INTO archive_data(source_table,source_id,nama,nik,tempat_lahir,tanggal_lahir,gender,alamat,total_count_before_archive,archived_by) VALUES(?,?,?,?,?,?,?,?,?,?)");
      $ins->bind_param('sissssssii',$table,$id,$r['nama'],$r['nik'],$r['tempat_lahir'],$date,$r['gender'],$r['alamat'],$total,$uid); $ins->execute();
      $del=$conn->prepare("DELETE FROM `$table` WHERE id=?"); $del->bind_param('i',$id); $del->execute();
      $conn->commit(); json_response(['success'=>true,'message'=>'Data dipindahkan ke arsip.']);
    } catch(Throwable $e) { $conn->rollback(); json_response(['success'=>false,'message'=>'Gagal mengarsipkan data.'],500); }
}
if ($action==='shuffle' && $_SERVER['REQUEST_METHOD']==='POST') {
    $ids=[]; $res=$conn->query("SELECT id FROM `$table`"); while($r=$res->fetch_assoc()) $ids[]=(int)$r['id'];
    shuffle($ids); $conn->begin_transaction();
    try { $stmt=$conn->prepare("UPDATE `$table` SET shuffle_order=? WHERE id=?"); $order=0;
      foreach($ids as $id){$order++;$stmt->bind_param('ii',$order,$id);$stmt->execute();}
      $conn->commit(); json_response(['success'=>true,'message'=>'Urutan data berhasil diacak.']);
    } catch(Throwable $e){$conn->rollback();json_response(['success'=>false,'message'=>'Shuffle gagal.'],500);}
}
if ($action==='archive_list') {
    $res=$conn->query("SELECT a.*,u.nama AS archived_by_name FROM archive_data a JOIN users u ON u.id=a.archived_by ORDER BY a.archived_at DESC");
    json_response(['success'=>true,'rows'=>$res->fetch_all(MYSQLI_ASSOC)]);
}
json_response(['success'=>false,'message'=>'Aksi tidak dikenal.'],400);
