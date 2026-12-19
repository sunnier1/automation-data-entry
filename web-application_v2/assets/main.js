const tbody=document.getElementById('dataBody'), search=document.getElementById('searchInput');
let rows=[];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const post=async(action,data={})=>{const fd=new FormData();fd.append('action',action);fd.append('table',window.ACTIVE_TABLE);Object.entries(data).forEach(([k,v])=>fd.append(k,v??''));const r=await fetch('api.php',{method:'POST',body:fd});const j=await r.json();if(!r.ok||!j.success)throw Error(j.message||'Permintaan gagal');return j;};
async function loadRows(){tbody.innerHTML='<tr><td colspan="10" class="empty-state">Memuat data...</td></tr>';
 try{const r=await fetch(`api.php?action=list&table=${encodeURIComponent(window.ACTIVE_TABLE)}`);const j=await r.json();if(!j.success)throw Error(j.message);rows=j.rows;render();}
 catch(e){tbody.innerHTML=`<tr><td colspan="10" class="empty-state">${esc(e.message)}</td></tr>`;}}
function render(){const term=search.value.toLowerCase();const filtered=rows.filter(r=>`${r.nama} ${r.nik} ${r.id}`.toLowerCase().includes(term));
 document.getElementById('rowCount').textContent=`${filtered.length} data`;
 if(!filtered.length){tbody.innerHTML='<tr><td colspan="10" class="empty-state">Tidak ada data yang cocok.</td></tr>';return;}
 tbody.innerHTML=filtered.map((r,i)=>`<tr data-id="${r.id}">
 <td><div class="action-pair"><button class="icon-btn edit" data-action="edit" title="Edit">✎</button><button class="icon-btn delete" data-action="delete" title="Hapus">⌫</button></div></td>
 <td class="number-cell">${i+1}</td><td class="name-cell">${esc(r.nama)}</td><td class="nik-cell">${esc(r.nik)}</td><td>${esc(r.tempat_lahir)}</td><td>${esc(r.tanggal_lahir||'—')}</td>
 <td><button class="mini-action copy" data-action="copy">▣ Copy</button></td>
 <td>
    <button class="mini-action down"
    data-action="down"
    data-id="${r.id}"
    ${Number(r.is_frozen) === 1 ? 'disabled' : ''}
    title="${Number(r.is_frozen) === 1
        ? 'Data sedang freeze selama 7 hari'
        : 'Gunakan data ini'}"
    >
    ${Number(r.is_frozen) === 1 ? 'Freeze' : '↓ Down'}
    </button>
 </td>
 <td><button class="icon-btn archive" data-action="archive" title="Archive">▤</button></td><td><span class="count-pill">${r.total_count}</span></td></tr>`).join('');}
search.addEventListener('input',render);
tbody.addEventListener('click',async e=>{const btn=e.target.closest('[data-action]');if(!btn)return;const tr=btn.closest('tr'),id=Number(tr.dataset.id),r=rows.find(x=>Number(x.id)===id);const action=btn.dataset.action;
 try{
 if(action==='edit'){document.getElementById('editOldId').value=r.id;document.getElementById('editId').value=r.id;document.getElementById('editNama').value=r.nama;document.getElementById('editNik').value=r.nik;document.getElementById('editTempat').value=r.tempat_lahir||'';document.getElementById('editTanggal').value=r.tanggal_lahir||'';document.getElementById('editError').textContent='';document.getElementById('editModal').hidden=false;return;}
 if(action==='copy'){const text=[r.nama,r.nik,r.tempat_lahir,r.tanggal_lahir].join('\t');await navigator.clipboard.writeText(text);notify('Data berhasil disalin.');return;}
 if(action==='delete') {
    document.getElementById('deleteId').value = r.id;

    document.getElementById('deleteNama').textContent = r.nama;
    document.getElementById('deleteNik').textContent = r.nik;
    document.getElementById('deleteTempat').textContent =
        r.tempat_lahir || '-';

    document.getElementById('deleteTanggal').textContent =
        r.tanggal_lahir || '-';

    document.getElementById('deleteTable').textContent =
        window.ACTIVE_TABLE.toUpperCase();

    document.getElementById('deleteReason').value = '';
    document.getElementById('deletePassword').value = '';
    document.getElementById('deleteError').textContent = '';

    document.getElementById('deleteModal').hidden = false;
    return;
}
if (action === 'archive') {

    document.getElementById('archiveNama').textContent = r.nama;
    document.getElementById('archiveModal').dataset.recordId = r.id;
    document.getElementById('archiveNik').textContent = r.nik;

    document.getElementById('archiveTempat').textContent =
        r.tempat_lahir || '-';

    document.getElementById('archiveTanggal').textContent =
        r.tanggal_lahir || '-';

    document.getElementById('archiveTable').textContent =
        window.ACTIVE_TABLE.toUpperCase();

    document.getElementById('archiveCount').textContent =
        r.total_count ?? 0;

    document.getElementById('archiveError').textContent = '';

    document.getElementById('archiveModal').hidden = false;

    return;
}

const result = await post(action, {id});
notify(result.message);
await loadRows();
 }catch(err){notify(err.message,true);}
});
document.querySelectorAll('[data-close]').forEach(b=>b.addEventListener('click',()=>document.getElementById(b.dataset.close).hidden=true));
document.getElementById('editForm').addEventListener('submit',async e=>{e.preventDefault();const fd=new FormData(e.currentTarget);try{const r=await fetch('api.php',{method:'POST',body:fd}),j=await r.json();if(!j.success)throw Error(j.message);document.getElementById('editModal').hidden=true;notify(j.message);await loadRows();}catch(err){document.getElementById('editError').textContent=err.message;}});
document.getElementById('shuffleButton').addEventListener('click',async()=>{try{const j=await post('shuffle');notify(j.message);await loadRows();}catch(e){notify(e.message,true);}});

function notify(message,error=false){let n=document.getElementById('toast');if(!n){n=document.createElement('div');n.id='toast';n.className='toast';document.body.append(n);}n.textContent=message;n.classList.toggle('error',error);n.classList.add('show');clearTimeout(window.toastTimer);window.toastTimer=setTimeout(()=>n.classList.remove('show'),2800);}
loadRows();

/* =========================================
   SIDEBAR TOGGLE
========================================= */

const sidebarToggle = document.getElementById('sidebarToggle');
const sidebarBackdrop = document.getElementById('sidebarBackdrop');

function closeSidebar() {
    document.body.classList.remove('sidebar-open');
}

sidebarToggle.addEventListener('click', () => {
    document.body.classList.toggle('sidebar-open');
});

sidebarBackdrop.addEventListener('click', closeSidebar);

// Tutup sidebar dengan tombol Escape
document.addEventListener('keydown', e => {
    if (e.key === 'Escape') {
        closeSidebar();
    }
});

// Tutup sidebar jika kembali ke Full View
window.addEventListener('resize', () => {
    if (window.innerWidth > 1100) {
        closeSidebar();
    }
});


/* =========================================
   SCROLL TOP & BOTTOM
========================================= */

document.getElementById('scrollTop').addEventListener('click', () => {
    window.scrollTo({
        top: 0,
        behavior: 'smooth'
    });
});

document.getElementById('scrollBottom').addEventListener('click', () => {
    window.scrollTo({
        top: document.documentElement.scrollHeight,
        behavior: 'smooth'
    });
});

/* =========================================
   DELETE WITH REASON & PASSWORD
========================================= */

document.getElementById('deleteForm').addEventListener(
    'submit',
    async function(e) {

        e.preventDefault();

        const form = e.currentTarget;
        const error = document.getElementById('deleteError');
        const submitButton = form.querySelector(
            'button[type="submit"]'
        );

        error.textContent = '';

        const fd = new FormData(form);
        fd.append('action', 'delete');
        fd.append('table', window.ACTIVE_TABLE);

        submitButton.disabled = true;
        submitButton.textContent = 'Memproses...';

        try {
            const response = await fetch('api.php', {
                method: 'POST',
                body: fd
            });

            const result = await response.json();

            if (!response.ok || !result.success) {
                throw new Error(result.message || 'Penghapusan gagal.');
            }

            document.getElementById('deleteModal').hidden = true;

            notify(result.message);

            await loadRows();

        } catch(err) {
            error.textContent = err.message;

        } finally {
            submitButton.disabled = false;
            submitButton.textContent = 'Hapus data';
        }
    }
);
/* =========================================
   ARCHIVE CONFIRMATION
========================================= */

const confirmArchiveButton =
    document.getElementById('confirmArchiveButton');

confirmArchiveButton.addEventListener('click', async function() {

    const modal = document.getElementById('archiveModal');
    const error = document.getElementById('archiveError');

    const id = Number(
        document.querySelector('#archiveModal')
            .dataset.recordId
    );

    if (!id) {
        error.textContent = 'ID data tidak ditemukan.';
        return;
    }

    confirmArchiveButton.disabled = true;
    confirmArchiveButton.textContent = 'Memproses...';

    try {

        const result = await post('archive', {id});

        modal.hidden = true;

        notify(result.message);

        await loadRows();

    } catch (err) {

        error.textContent = err.message;

    } finally {

        confirmArchiveButton.disabled = false;
        confirmArchiveButton.textContent = 'Ya, arsipkan';

    }

});