# LAPH CAFE - He thong quan ly goi mon tai quay (Nhom 11)

Do an mon Nhap mon Cong nghe phan mem / He co so du lieu.
Cong nghe: Python (Flask) + Microsoft SQL Server (pyodbc) + HTML/CSS/JS.

## 1. Thanh vien & Phan cong
- Mai Quoc Trung (quoctrung05072004-hub): Backend Order API, SQL Server, Huy don (US13), Tich hop he thong
- Truong Dinh Vu (vu175070-laph): Menu CSV 38 mon, ham tinh tien, bao cao doanh thu & ca (US14, US15)
- Xa Anh Tho (kaido-911): CSDL SQL Server 11 bang, seed 38 mon that, diem thanh vien (US05, US12, US16)
- Ngoc Anh (angt22588-glitch): Giao dien Thu ngan, hoa don in & dang nhap co ban (US01, US03)
- Mai Van Cuong (cuong2k7-b): Giao dien Pha che & hang cho san sang (US07, US08, US09)
- Le Viet Hung (hungvietle1609-stack): API Menu GET /api/products, kiem thu & chat luong (US02, US10, US11)

## 2. Cai dat & Chay he thong
1. Cai thu vien:
   python -m pip install -r requirements.txt
   python -m pip install -r requirements-dev.txt
2. Khoi tao SQL Server (LaphCafeDB) trong SSMS:
   - Chay LaphCafeDB_Schema.sql
   - Chay LaphCafeDB_Seed_And_Verify.sql
3. Chay server Flask:
   $env:LAPH_DB_SERVER = ".\SQLEXPRESS"
   $env:LAPH_DB_NAME = "LaphCafeDB"
   python app.py

## 3. Cac man hinh (http://127.0.0.1:5000/)
- /cashier/ : Thu ngan (38 mon that, ghi chu rieng, thanh toan & in hoa don)
- /barista/ : Pha che (hang cho & cap nhat trang thai don)
- /service/ : Phuc vu (mon san sang, vi tri khach, xac nhan giao, dong phien)
- /admin/   : Quan ly Menu (bat/tat het hang & cap nhat gia trong SQL Server)
- /reports/ : Bao cao Doanh thu, Loi nhuan uoc tinh, Top mon & Doi soat ca (Sang/Chieu/Toi)

## 4. Kiem thu tu dong
python -m pytest -q

## 5. Jira
https://quoctrung05072004.atlassian.net/jira/software/projects/LAPH11/boards/3/backlog
