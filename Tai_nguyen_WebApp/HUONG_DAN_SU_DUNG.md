# HƯỚNG DẪN WEBAPP HÓA HỌC 10 – CHUYÊN ĐỀ 2

## Bố cục thư mục

```text
WebApp_Hoa10_LuyenDe/
├── index.html                  ← MỞ TỆP NÀY ĐỂ CHẠY WEBAPP
└── Tai_nguyen_WebApp/         ← TOÀN BỘ TỆP CÒN LẠI Ở ĐÂY
    ├── server.py
    ├── du_lieu_de_thi.js
    ├── ba-de-thi-du-lieu-goc.json
    ├── luyen-de.css
    ├── ma-nguon-luyen-de.js
    ├── HUONG_DAN_GIAO_VIEN_VA_DAP_AN_3_DE.md
    ├── BAO_CAO_RAO_SOAT_DE.md
    ├── H10_CHUONG 2_DE 1(2).docx
    ├── H10_CHUONG 2_DE 2(2).docx
    ├── H10_CHUONG 2_DE 3(2).docx
    └── ... các tài liệu Word, sơ đồ tư duy, JSON nền
```

Không đổi tên `index.html`. Bản HTML gốc đã tích hợp sẵn CSS, dữ liệu đề thi và hình công thức, nên chạy ngoại tuyến bằng cách nhấp đúp mà không cần Internet. Các file riêng trong thư mục tài nguyên giúp giáo viên đối chiếu với nguồn. Nếu chỉnh sửa `ba-de-thi-du-lieu-goc.json`, hãy chạy `python dong_goi.py` từ thư mục tài nguyên để tạo lại `index.html`. Thay đổi trực tiếp các file dữ liệu mà không chạy đóng gói sẽ **không** cập nhật bản HTML đã xuất.

## Học sinh làm trực tiếp trên WebApp

1. Nhấp đúp vào `index.html`, mở bằng Chrome/Edge.
2. Chọn **Hồ sơ học sinh** và nhập đầy đủ họ tên, lớp; nhấn **Lưu**.
3. Chọn **📝 Luyện đề Chương 2**, chọn **Đề số 1**, **Đề số 2** hoặc **Đề số 3**.
4. Làm bài trong **50 phút**. Với Phần I chọn nút A/B/C/D; với Phần II chọn Đúng/Sai cho từng ý a,b,c,d; với Phần III nhập kết quả số.
5. Dùng các ô số thứ tự và nút trước/sau để chuyển câu. Đáp án đang làm được lưu trong trình duyệt trên thiết bị; có thể tiếp tục trước khi hết hạn.
6. Nhấn **Nộp bài**. Hệ thống nhắc nếu còn câu chưa trả lời, sau đó chấm theo đáp án từ nguồn đề Word.
7. Đọc lại **toàn bộ nội dung câu hỏi, phương án đã chọn, đáp án đúng và lời giải chi tiết**. Có nút chỉ xem các câu chưa đúng.
8. Kết quả đã nộp hiện trong **Luyện đề Chương 2** và **Tiến độ**. Có thể lưu bản JSON.

## Cách tính điểm và giới hạn

- Phần I: 0,25 điểm cho mỗi câu A–D đúng.
- Phần II: Mỗi bộ 4 ý đúng/sai: đúng 0/1/2/3/4 ý tương ứng 0/0,1/0,25/0,5/1,0 điểm.
- Phần III: 0,25 điểm cho mỗi câu trả lời ngắn đúng. Cho phép dấu phẩy/dấu chấm khi nhập thập phân.
- Đề 1 có 5 câu trả lời ngắn (thang thô tối đa 9,75), hệ thống quy đổi về thang 10. Đề 2 và Đề 3 có 6 câu trả lời ngắn (thang 10).
- Điểm và hướng dẫn giải hiện theo tài liệu nguồn để giáo viên kiểm soát; chưa phải chứng nhận thẩm định chuyên môn độc lập toàn bộ ngân hàng.
- Công thức/phương trình từ Word dưới dạng đối tượng được giữ bằng hình xuất từ bản Word gốc để không mất dữ kiện.

## Chế độ giáo viên

- Chọn **Giáo viên → Bộ đề từ Word** để xem từng đề, câu hỏi, đáp án, lời giải.
- Sơ đồ tư duy, 118 nguyên tố, 5 trò chơi, Flashcards, câu hỏi nền và Đúng/Sai của các phiên bản trước tiếp tục được giữ.
- Chế độ HTML ngoại tuyến chỉ lưu điểm trên máy đó, không tổng hợp được mọi học sinh trên nhiều thiết bị.

## Dùng máy chủ để lưu kết quả nhiều học sinh

Từ thư mục **Tai_nguyen_WebApp** chạy:

Windows PowerShell (đặt mật khẩu riêng, tối thiểu 12 ký tự):
```powershell
$env:HOA10_TEACHER_PASSWORD="ThayBangMatKhauBaoMatRieng"
python server.py --host 0.0.0.0 --port 8765
```

Học sinh mở đường dẫn `http://<IP-máy-chủ>:8765/` trên cùng mạng. Học sinh chỉ gửi dữ liệu nếu đã chọn đồng ý trong hồ sơ. Giáo viên sử dụng mục Báo cáo trên WebApp để xem thống kê tập trung sau khi nhập mật khẩu máy chủ. Điểm thập phân từ ba đề Word cũng được lưu trên máy chủ.

**Bảo mật và quyền riêng tư:** cần cân nhắc quyền truy cập, sao lưu và thời hạn giữ dữ liệu học sinh; chỉ công bố máy chủ ra Internet khi có HTTPS, xác thực và cấu hình an toàn. Chế độ giáo viên trong HTML ngoại tuyến không phải hệ thống phân quyền bảo mật thực sự.

## Nguồn tài liệu

Chuyên đề 2: Bảng tuần hoàn Hóa học 10 (9 Word không trùng), sơ đồ tư duy gốc, ba đề H10_CHUONG 2_DE 1/2/3 (2).docx.

**Tác giả giải pháp:** Giáo viên Lê Bá Nhẫn – Trường THPT Hòn Đất (Tỉnh An Giang).
