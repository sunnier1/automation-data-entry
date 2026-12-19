
/* =========================================
   DATAHUB DASHBOARD
========================================= */

const $ = id => document.getElementById(id);

const monthFilter = $('monthFilter');
const yearFilter = $('yearFilter');

const detailStart = $('detailStart');
const detailEnd = $('detailEnd');
const detailTableFilter = $('detailTableFilter');

let dashboardData = null;

const numberFormat = value =>
    Number(value || 0).toLocaleString('id-ID');

const escapeHTML = value =>
    String(value ?? '').replace(/[&<>"']/g, c => ({
        '&':'&amp;',
        '<':'&lt;',
        '>':'&gt;',
        '"':'&quot;',
        "'":'&#39;'
    }[c]));


function monthRange(month, year) {

    const start = `${year}-${String(month).padStart(2,'0')}-01`;

    const lastDay = new Date(year, month, 0)
        .getDate();

    const end = `${year}-${String(month).padStart(2,'0')}-${lastDay}`;

    return {start, end};
}


/* =========================================
   LOAD DASHBOARD
========================================= */

async function loadDashboard() {

    const month = monthFilter.value;
    const year = yearFilter.value;

    const range = monthRange(month, year);

    if (!detailStart.value || !detailEnd.value) {
        detailStart.value = range.start;
        detailEnd.value = range.end;
    }

    const params = new URLSearchParams({
        month,
        year,
        table: detailTableFilter.value,
        start_date: detailStart.value,
        end_date: detailEnd.value
    });

    $('totalUsage').textContent = '...';
    $('myUsage').textContent = '...';
    $('uniqueNik').textContent = '...';
    $('deletedTotal').textContent = '...';

    try {

        const response = await fetch(
            `dashboard_api.php?${params.toString()}`
        );

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.message || 'Gagal memuat Dashboard.');
        }

        dashboardData = result;

        renderOverview(result);
        renderTableChart(result.table_usage);
        renderUserChart(result.user_usage);
        renderMyDetails(result.my_details);
        renderDeleted(result.deleted_details);

    } catch(error) {

        console.error(error);

        $('totalUsage').textContent = '-';
        $('myUsage').textContent = '-';
        $('uniqueNik').textContent = '-';
        $('deletedTotal').textContent = '-';

        $('tableChart').innerHTML =
            `<div class="dashboard-empty">${escapeHTML(error.message)}</div>`;

        $('userChart').innerHTML =
            `<div class="dashboard-empty">${escapeHTML(error.message)}</div>`;

        $('myDetailsBody').innerHTML =
            `<tr><td colspan="6" class="dashboard-empty">${escapeHTML(error.message)}</td></tr>`;

        $('deletedBody').innerHTML =
            `<tr><td colspan="7" class="dashboard-empty">${escapeHTML(error.message)}</td></tr>`;
    }
}


/* =========================================
   OVERVIEW
========================================= */

function renderOverview(data) {

    $('totalUsage').textContent =
        numberFormat(data.overview.total_usage);

    $('myUsage').textContent =
        numberFormat(data.overview.my_usage);

    $('uniqueNik').textContent =
        numberFormat(data.overview.unique_nik);

    $('deletedTotal').textContent =
        numberFormat(data.overview.deleted_total);
}


/* =========================================
   BAR CHART
========================================= */

function renderBars(element, data, labelKey, colorName) {

    if (!data.length) {
        element.innerHTML =
            '<div class="dashboard-empty">Belum ada aktivitas pada periode ini.</div>';
        return;
    }

    const max = Math.max(
        1,
        ...data.map(item => Number(item.total))
    );

    element.innerHTML = data.map(item => {

        const total = Number(item.total);
        const percentage = (total / max) * 100;

        return `
            <div class="bar-item">

                <div class="bar-info">
                    <strong>${escapeHTML(item[labelKey])}</strong>
                    <span>${numberFormat(total)}</span>
                </div>

                <div class="bar-track">
                    <div class="bar-fill ${colorName}"
                         style="width:${percentage}%">
                    </div>
                </div>

            </div>
        `;

    }).join('');
}


function renderTableChart(data) {

    const labels = {
        pmk: 'PMK',
        pb: 'PB',
        sbk: 'SBK',
        serumpun: 'Serumpun'
    };

    const normalized = data.map(item => ({
        table: labels[item.data_table] || item.data_table,
        total: item.total
    }));

    renderBars(
        $('tableChart'),
        normalized,
        'table',
        'table-color'
    );
}


function renderUserChart(data) {

    const normalized = data.map(item => ({
        nama: item.nama,
        total: item.total
    }));

    renderBars(
        $('userChart'),
        normalized,
        'nama',
        'user-color'
    );
}


/* =========================================
   MY USAGE DETAILS
========================================= */

function renderMyDetails(data) {

    const body = $('myDetailsBody');

    if (!data.length) {

        body.innerHTML = `
            <tr>
                <td colspan="6" class="dashboard-empty">
                    Tidak ada penggunaan pada periode yang dipilih.
                </td>
            </tr>
        `;

        $('myDetailsFooter').textContent = '0 data';
        return;
    }

    body.innerHTML = data.map((item,index) => `

        <tr>
            <td>${index + 1}</td>

            <td class="name-cell">
                ${escapeHTML(item.nama)}
            </td>

            <td class="nik-cell">
                ${escapeHTML(item.nik)}
            </td>

            <td>
                ${escapeHTML(item.data_table.toUpperCase())}
            </td>

            <td>
                <span class="count-pill">
                    ${numberFormat(item.total_usage)}
                </span>
            </td>

            <td>
                ${escapeHTML(item.last_used)}
            </td>
        </tr>

    `).join('');

    $('myDetailsFooter').textContent =
        `${data.length} data ditampilkan (maksimal 500 grup).`;
}


/* =========================================
   DELETED HISTORY
========================================= */

function renderDeleted(data) {

    const body = $('deletedBody');

    if (!data.length) {

        body.innerHTML = `
            <tr>
                <td colspan="7" class="dashboard-empty">
                    Tidak ada data yang dihapus pada periode ini.
                </td>
            </tr>
        `;

        $('deletedFooter').textContent = '0 data';
        return;
    }

    body.innerHTML = data.map((item,index) => `

        <tr>

            <td>${index + 1}</td>

            <td class="name-cell">
                ${escapeHTML(item.nama)}
            </td>

            <td class="nik-cell">
                ${escapeHTML(item.nik)}
            </td>

            <td>
                ${escapeHTML(item.source_table.toUpperCase())}
            </td>

            <td>
                ${escapeHTML(item.deletion_reason)}
            </td>

            <td>
                ${escapeHTML(item.deleted_by_name)}
            </td>

            <td>
                ${escapeHTML(item.deleted_at)}
            </td>

        </tr>

    `).join('');

    $('deletedFooter').textContent =
        `${data.length} data ditampilkan (maksimal 500).`;
}


/* =========================================
   FILTER EVENTS
========================================= */

$('applyPeriod').addEventListener('click', () => {

    const range = monthRange(
        Number(monthFilter.value),
        Number(yearFilter.value)
    );

    detailStart.value = range.start;
    detailEnd.value = range.end;

    loadDashboard();
});


$('applyDetail').addEventListener('click', () => {

    if (detailStart.value > detailEnd.value) {
        alert('Tanggal mulai tidak boleh melebihi tanggal akhir.');
        return;
    }

    loadDashboard();
});


/* =========================================
   SIDEBAR
========================================= */

const sidebarToggle = $('sidebarToggle');
const sidebarBackdrop = $('sidebarBackdrop');

sidebarToggle.addEventListener('click', () => {
    document.body.classList.toggle('sidebar-open');
});

sidebarBackdrop.addEventListener('click', () => {
    document.body.classList.remove('sidebar-open');
});

document.addEventListener('keydown', e => {

    if (e.key === 'Escape') {
        document.body.classList.remove('sidebar-open');
    }

});

window.addEventListener('resize', () => {

    if (window.innerWidth > 1100) {
        document.body.classList.remove('sidebar-open');
    }

});


/* =========================================
   INITIAL LOAD
========================================= */

const initialRange = monthRange(
    window.DASHBOARD_MONTH,
    window.DASHBOARD_YEAR
);

detailStart.value = initialRange.start;
detailEnd.value = initialRange.end;

loadDashboard();
