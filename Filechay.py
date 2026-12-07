import os
import json

thu_muc = os.path.dirname(os.path.abspath(__file__))
file_du_lieu = os.path.join(thu_muc, "VNM_2.json")

bang_cao_do = {
    "BìnhĐại": 1.05, "BaTri": 1.05, "ThạnhPhú": 1.00,
    "GiồngTrôm": 1.25, "MỏCàyNam": 1.25, "MỏCàyBắc": 1.35,
    "ChâuThành": 1.40, "BếnTre": 1.45, "ChợLách": 1.55,
    "VũngLiêm": 1.30, "TràÔn": 1.35, "MangThít": 1.45,
    "TamBình": 1.45, "LongHồ": 1.50, "VĩnhLong": 1.55,
    "BìnhMinh": 1.60, "BìnhTân": 1.60,
    "DuyênHải": 1.00, "CầuNgang": 1.15, "TràCú": 1.20,
    "TiểuCần": 1.35, "CầuKè": 1.40, "CàngLong": 1.40, "TràVinh": 1.45
}

def tach_ten(chuoi):
    ket_qua = ""
    for i in range(len(chuoi)):
        if i > 0 and chuoi[i].isupper() and chuoi[i - 1].islower():
            ket_qua += " "
        ket_qua += chuoi[i]
    return ket_qua

def doi_toa_do(kd, vd):
    x = ((kd - 105.65) / (106.85 - 105.65)) * 1000
    y = 800 - ((vd - 9.50) / (10.40 - 9.50)) * 800
    return round(x, 1), round(y, 1)

def lay_vong_toa_do(mang, ket_qua):
    if not isinstance(mang, list) or len(mang) == 0:
        return
    if isinstance(mang[0], list) and len(mang[0]) >= 2 and isinstance(mang[0][0], (int, float)):
        ket_qua.append(mang)
    else:
        for item in mang:
            lay_vong_toa_do(item, ket_qua)

with open(file_du_lieu, "r", encoding="utf-8") as f:
    du_lieu = json.load(f)

ba_tinh = ["BếnTre", "VĩnhLong", "TràVinh"]
svg_huyen = ""

for kv in du_lieu["features"]:
    props = kv["properties"]
    tinh = str(props.get("NAME_1", "")).strip()
    huyen = str(props.get("NAME_2", "")).strip()

    if tinh in ba_tinh:
        cao_do = 1.45
        if huyen == "ChâuThành" and tinh == "TràVinh":
            cao_do = 1.30
        elif huyen in bang_cao_do:
            cao_do = bang_cao_do[huyen]

        cac_vong = []
        lay_vong_toa_do(kv["geometry"]["coordinates"], cac_vong)

        d_path = ""
        tx_tong, ty_tong, dem = 0.0, 0.0, 0

        for idx_v, vong in enumerate(cac_vong):
            for idx_d, pt in enumerate(vong):
                px, py = doi_toa_do(pt[0], pt[1])
                d_path += f"{'M' if idx_d == 0 else 'L'}{px},{py} "
                if idx_v == 0 and idx_d % 3 == 0:
                    tx_tong += px
                    ty_tong += py
                    dem += 1
            d_path += "Z "

        ten_h = tach_ten(huyen)
        ten_t = tach_ten(tinh)
        tx = round(tx_tong / dem, 1) if dem > 0 else 0
        ty = round(ty_tong / dem, 1) if dem > 0 else 0

        svg_huyen += f'<path d="{d_path.strip()}" class="vung-huyen" fill="#e9f5db" data-h="{ten_h}" data-t="{ten_t}" data-cd="{cao_do}"></path>\n'
        svg_huyen += f'<text x="{tx}" y="{ty}" class="nhan-ten">{ten_h}</text>\n'

html_phan_1 = """<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <title>Mô phỏng Ngập lụt 3 Tỉnh ĐBSCL</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: Arial, sans-serif; display: flex; flex-direction: column; height: 100vh; overflow: hidden; background: #bce0fd; }
        #header { height: 50px; background: #003566; color: white; display: flex; align-items: center; justify-content: space-between; padding: 0 20px; }
        #header h2 { font-size: 16px; }
        .tag { background: #d62828; padding: 4px 10px; border-radius: 4px; font-size: 12px; font-weight: bold; }
        #container { flex: 1; display: flex; overflow: hidden; }
        #khung-ban-do { flex: 1; position: relative; cursor: grab; background: #bce0fd; }
        svg { width: 100%; height: 100%; display: block; }
        .vung-huyen { stroke: #2d6a4f; stroke-width: 1.2; cursor: pointer; }
        .vung-huyen:hover { stroke: #003566; stroke-width: 2.5; }
        .nhan-ten { font-size: 10px; font-weight: bold; fill: #1d3557; text-anchor: middle; pointer-events: none; paint-order: stroke; stroke: white; stroke-width: 2.5px; }
        .duong-quoc-lo { fill: none; stroke: #b5179e; stroke-width: 2.5; stroke-dasharray: 6, 5; pointer-events: none; }
        #nut-zoom { position: absolute; top: 15px; left: 15px; display: flex; flex-direction: column; gap: 5px; z-index: 10; }
        .btn-z { width: 32px; height: 32px; background: white; border: 1px solid #888; border-radius: 4px; font-weight: bold; font-size: 16px; cursor: pointer; }
        #bang-thong-tin { position: absolute; background: white; border: 1px solid #003566; padding: 8px 12px; border-radius: 5px; font-size: 12px; display: none; pointer-events: none; box-shadow: 0 2px 8px rgba(0,0,0,0.2); z-index: 20; line-height: 1.5; }
        #bang-dieu-khien { width: 340px; background: white; padding: 15px; border-left: 1px solid #ccc; overflow-y: auto; z-index: 10; }
        .tieu-de-muc { font-size: 12px; font-weight: bold; color: #003566; border-bottom: 2px solid #003566; padding-bottom: 4px; margin: 15px 0 8px 0; }
        .btn-tinh { width: 48%; padding: 8px; margin: 3px 0.5%; background: #f0f4f8; color: #003566; border: 1px solid #bcd0e5; border-radius: 4px; font-weight: bold; cursor: pointer; }
        .btn-tinh:hover { background: #003566; color: white; }
        input[type=range] { width: 100%; margin: 8px 0; cursor: pointer; }
        #btn-cong { width: 100%; padding: 10px; margin-top: 8px; background: #2a9d8f; color: white; border: none; border-radius: 4px; font-weight: bold; cursor: pointer; }
        .chu-giai { background: #f8f9fa; padding: 8px; border: 1px solid #ddd; border-radius: 4px; font-size: 12px; }
        .dong-chu-giai { display: flex; align-items: center; margin: 4px 0; }
        .o-mau { width: 14px; height: 14px; margin-right: 8px; border: 1px solid #555; }
        #bao-cao { background: #fff5f5; border: 1px solid #f5c2c7; padding: 8px; border-radius: 4px; font-size: 12px; max-height: 170px; overflow-y: auto; margin-top: 8px; line-height: 1.5; }
    </style>
</head>
<body>
<div id="header">
    <h2>HỆ THỐNG GIÁM SÁT & CẢNH BÁO NGẬP LỤT (VĨNH LONG - TRÀ VINH - BẾN TRE)</h2>
    <span class="tag">DỮ LIỆU CẤP HUYỆN</span>
</div>
<div id="container">
    <div id="khung-ban-do">
        <div id="nut-zoom">
            <button type="button" class="btn-z" onclick="phongTo(1.25)">+</button>
            <button type="button" class="btn-z" onclick="phongTo(0.8)">-</button>
            <button type="button" class="btn-z" style="font-size:12px;" onclick="veMacDinh()">⌂</button>
        </div>
        <div id="bang-thong-tin"></div>
        <svg id="ban-do-svg" viewBox="0 0 1000 800">
            __SVG_HUYEN__
            <path d="M579.2,55.1 L604.2,141.3 L566.7,248.9 L558.3,368.9 L579.2,413.3" class="duong-quoc-lo"></path>
            <path d="M604.2,141.3 L400.0,120.0 L268.3,130.7" class="duong-quoc-lo"></path>
            <path d="M268.3,130.7 L437.5,271.1 L579.2,413.3" class="duong-quoc-lo"></path>
            <path d="M145.8,297.8 L229.2,386.7 L345.8,457.8 L454.2,528.9 L504.2,626.7" class="duong-quoc-lo"></path>
            <path d="M212.5,111.1 L268.3,130.7 L137.5,324.4" class="duong-quoc-lo"></path>
        </svg>
    </div>
    <div id="bang-dieu-khien">
        <div class="tieu-de-muc" style="margin-top:0;">1. CHỌN KHU VỰC QUAN SÁT</div>
        <button type="button" class="btn-tinh" onclick="xemTinh(666, 280, 2.0)">📍 Tỉnh Bến Tre</button>
        <button type="button" class="btn-tinh" onclick="xemTinh(275, 250, 2.0)">📍 Tỉnh Vĩnh Long</button>
        <button type="button" class="btn-tinh" onclick="xemTinh(558, 515, 2.0)">📍 Tỉnh Trà Vinh</button>
        <button type="button" class="btn-tinh" onclick="veMacDinh()">🌐 Toàn cảnh 3 Tỉnh</button>

        <div class="tieu-de-muc">2. THIẾT LẬP KỊCH BẢN THIÊN TAI</div>
        <label style="font-size:13px;">Mực nước triều cường: <span id="hien-trieu" style="color:#d62828; font-weight:bold;">1.30</span> m</label>
        <input type="range" id="thanh-trieu" min="0.8" max="2.6" step="0.05" value="1.3" oninput="capNhat()">

        <label style="font-size:13px;">Lượng mưa nội đồng: <span id="hien-mua" style="color:#003566; font-weight:bold;">30</span> mm/giờ</label>
        <input type="range" id="thanh-mua" min="0" max="200" step="10" value="30" oninput="capNhat()">

        <button type="button" id="btn-cong" onclick="doiCong()">HỆ THỐNG CỐNG NGĂN TRIỀU: MỞ</button>

        <div class="tieu-de-muc">3. CHÚ GIẢI CẤP ĐỘ NGẬP</div>
        <div class="chu-giai">
            <div class="dong-chu-giai"><div class="o-mau" style="background:#e9f5db;"></div> An toàn (Không ngập)</div>
            <div class="dong-chu-giai"><div class="o-mau" style="background:#ffd166;"></div> Cấp 1: Ngập nhẹ (< 0.25m)</div>
            <div class="dong-chu-giai"><div class="o-mau" style="background:#f77f00;"></div> Cấp 2: Ngập vừa (0.25 - 0.50m)</div>
            <div class="dong-chu-giai"><div class="o-mau" style="background:#d62828;"></div> Cấp 3: Ngập sâu nguy hiểm (> 0.50m)</div>
            <div class="dong-chu-giai"><div style="width:14px; height:3px; background:#b5179e; margin-right:8px;"></div> Tuyến Quốc lộ huyết mạch</div>
        </div>

        <div class="tieu-de-muc">4. BÁO CÁO CẢNH BÁO TRỰC TUYẾN</div>
        <div id="thong-ke" style="font-size:12px; font-weight:bold; color:#003566;">Đang tính toán...</div>
        <div id="bao-cao">Tất cả khu vực đang an toàn.</div>
    </div>
</div>
"""

ma_js = """
    var svg = document.getElementById("ban-do-svg");
    var hopThongTin = document.getElementById("bang-thong-tin");
    var dsHuyen = document.querySelectorAll(".vung-huyen");
    var congMo = true;
    var vx = 0, vy = 0, vw = 1000, vh = 800;

    function suaViewBox() { svg.setAttribute("viewBox", vx + " " + vy + " " + vw + " " + vh); }
    function phongTo(k) {
        var rw = vw / k, rh = vh / k;
        vx += (vw - rw) / 2; vy += (vh - rh) / 2;
        vw = rw; vh = rh; suaViewBox();
    }
    function veMacDinh() { vx = 0; vy = 0; vw = 1000; vh = 800; suaViewBox(); }
function xemTinh(cx, cy, z) { vw = 1000 / z; vh = 800 / z; vx = cx - vw / 2; vy = cy - vh / 2; suaViewBox(); }
var keo = false, cx0 = 0, cy0 = 0;
svg.onmousedown = function(e) { keo = true; cx0 = e.clientX; cy0 = e.clientY; };
window.onmousemove = function(e) {
if (!keo) return;
vx -= (e.clientX - cx0) * (vw / svg.clientWidth);
vy -= (e.clientY - cy0) * (vh / svg.clientHeight);
cx0 = e.clientX; cy0 = e.clientY; suaViewBox();
};
window.onmouseup = function() { keo = false; };
function doiCong() {
congMo = !congMo;
var b = document.getElementById("btn-cong");
b.innerText = congMo ? "HỆ THỐNG CỐNG NGĂN TRIỀU: MỞ" : "HỆ THỐNG CỐNG NGĂN TRIỀU: ĐÓNG / NGHẸT";
b.style.background = congMo ? "#2a9d8f" : "#d62828";
capNhat();
}
function capNhat() {
var trieu = parseFloat(document.getElementById("thanh-trieu").value);
var mua = parseInt(document.getElementById("thanh-mua").value);
document.getElementById("hien-trieu").innerText = trieu.toFixed(2);
document.getElementById("hien-mua").innerText = mua;
var mucNuoc = trieu + (mua * (congMo ? 0.0012 : 0.0035));
var demNgap = 0, baoCao = "";
for (var i = 0; i < dsHuyen.length; i++) {
(function(el) {
var h = el.getAttribute("data-h");
var t = el.getAttribute("data-t");
var cd = parseFloat(el.getAttribute("data-cd"));
var sau = mucNuoc - cd;
var mau = "#e9f5db";
if (sau > 0.50) mau = "#d62828";
else if (sau > 0.25) mau = "#f77f00";
else if (sau > 0) mau = "#ffd166";
el.setAttribute("fill", mau);
if (sau > 0) {
demNgap++;
var cap = sau > 0.5 ? "🔴 Cấp 3" : (sau > 0.25 ? "🟠 Cấp 2" : "🟡 Cấp 1");
baoCao += "" + cap + " " + h + " (" + t + "): +" + sau.toFixed(2) + "m";
}
el.onmousemove = function(e) {
hopThongTin.style.display = "block";
hopThongTin.style.left = (e.clientX + 15) + "px";
hopThongTin.style.top = (e.clientY + 15) + "px";
var tt = sau > 0 ? "Ngập sâu: +" + sau.toFixed(2) + " m" : "An toàn";
hopThongTin.innerText = h + " - " + t + " | Cao độ: " + cd + "m | Mực nước: " + mucNuoc.toFixed(2) + "m | " + tt;
};
el.onmouseleave = function() { hopThongTin.style.display = "none"; };
})(dsHuyen[i]);
}
document.getElementById("thong-ke").innerText = "Cảnh báo: " + demNgap + " / " + dsHuyen.length + " Huyện, Thị xã bị ngập";
document.getElementById("bao-cao").innerHTML = baoCao || "Tất cả " + dsHuyen.length + " đơn vị hành chính đang an toàn.";
}
capNhat();
"""

the_mo_js = "<" + "script>"
the_dong_js = "<" + "/script>"
html_hoan_chinh = html_phan_1.replace("SVG_HUYEN", svg_huyen) + the_mo_js + ma_js + the_dong_js + "\n\n"
file_xuat = os.path.join(thu_muc, "BanDo_3Tinh_Chuan.html")
with open(file_xuat, "w", encoding="utf-8") as f:
   f.write(html_hoan_chinh)
os.system(f'open -a "Google Chrome" "{file_xuat}"')
print("✅ Đã mở bản đồ tương tác hoàn chỉnh trên Google Chrome!")