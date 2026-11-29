# WEBAPP HÓA HỌC 10 – 5 TRÒ CHƠI + ĐÚNG/SAI + THỐNG KÊ

**Tác giả giải pháp:** Giáo viên: Lê Bá Nhẫn – Trường THPT Hòn Đất (Tỉnh An Giang)

## 1. Các nội dung chính

- 5 trò chơi: Vương quốc Nguyên tố, Thám tử Bảng tuần hoàn, Đường đua Tính tuần hoàn, Phòng thí nghiệm Oxide, Đấu trường Hóa học 10.
- Hai vai trò giáo viên và học sinh; 5 phần kiến thức với mục **Kiến thức cần nắm**, sơ đồ tư duy gốc, 118 nguyên tố và 45 Flashcards.
- 140 câu trắc nghiệm đã biên soạn kèm lời giải, kho **318 mục câu hỏi nguồn** để giáo viên đối chiếu (không coi tất cả đã chuẩn hóa).
- Bổ sung **20 bộ Đúng/Sai, 80 nhận định**, mỗi bộ 4 ý, mỗi ý có giải thích.
- **Hồ sơ:** học sinh nhập họ tên và lớp trước khi làm bài, có tùy chọn đồng ý gửi kết quả lên máy chủ.
- **Sau nộp bài:** hiện đủ câu hỏi, bốn phương án, đáp án đúng, phương án đã chọn và lời giải; xem lại trong mục Tiến độ.
- **Hướng dẫn:** có từng mục hướng dẫn cho tất cả màn hình, 5 trò chơi, bài Đúng/Sai và khu vực giáo viên.
- **Theo dõi:** lưu lịch sử tại trình duyệt; có thêm máy chủ Python/SQLite tùy chọn để tổng hợp kết quả nhiều máy.

## 2. Sử dụng không cần Internet

1. Mở `index.html` bằng Chrome hoặc Edge.
2. Chọn **Hồ sơ học sinh**, nhập họ tên và lớp, nhấn **Lưu hồ sơ**.
3. Chọn Lộ trình, Sơ đồ tư duy, 118 nguyên tố, Luyện tập, Đúng / Sai, 5 trò chơi.
4. Khi nộp bài, xem bảng giải thích và vào Tiến độ để mở lại bài.
5. Chế độ Giáo viên có thể sửa ngân hàng câu hỏi, phần học, vòng chơi và Đúng/Sai.

**Quan trọng:** khi mở trực tiếp `index.html`, điểm số chỉ được lưu tại trình duyệt đó. Học sinh khác dùng máy khác không xuất hiện trong báo cáo chung. Không xóa dữ liệu trình duyệt nếu chưa sao lưu. Khu vực giáo viên trong bản HTML ngoại tuyến **không có phân quyền bảo mật**; đáp án là một phần của HTML.

## 3. Sử dụng trên mạng nội bộ – tổng hợp điểm từ nhiều thiết bị

Máy giáo viên cần **Python 3.9+**; server dùng thư viện chuẩn, không cần pip.

### Trên Windows (PowerShell)

Mở thư mục chứa `index.html` và `server.py`, khởi động:

```powershell
$env:HOA10_TEACHER_PASSWORD = "MOT_MAT_KHAU_MANH_TREN_12_KY_TU"
python server.py --host 0.0.0.0 --port 8765
```

Trên Windows CMD:

```bat
set HOA10_TEACHER_PASSWORD=MOT_MAT_KHAU_MANH_TREN_12_KY_TU
python server.py --host 0.0.0.0 --port 8765
```

Trên macOS/Linux:

```bash
export HOA10_TEACHER_PASSWORD='MOT_MAT_KHAU_MANH_TREN_12_KY_TU'
python3 server.py --host 0.0.0.0 --port 8765
```

Cần thay mật khẩu ví dụ bằng mật khẩu thực sự mạnh, không chia sẻ cho học sinh. Giáo viên xác định IP mạng nội bộ của máy chủ (ví dụ `192.168.1.10`), học sinh mở **`http://192.168.1.10:8765`** trên các thiết bị cùng mạng. Địa chỉ này chỉ là minh họa, không phải địa chỉ đã triển khai. Kiểm tra tường lửa và quyền truy cập mạng nội bộ nếu cần.

**Không mở tệp `index.html` từ ổ đĩa để sử dụng thống kê nhiều máy.** Học sinh phải mở địa chỉ HTTP của máy chủ trên. Máy chủ phải chạy liên tục trong thời gian làm bài.

Khi học sinh đánh dấu đồng ý chia sẻ dữ liệu trên biểu mẫu Hồ sơ, các lượt nộp bài sẽ được gửi đến máy chủ. Nếu mạng mất tạm thời, hệ thống giữ hàng đợi cục bộ và thử gửi lại khi trang có kết nối máy chủ lần tiếp theo.

### Báo cáo giáo viên

1. Vào vai trò Giáo viên → **Báo cáo – tiến độ**.
2. Nhập mật khẩu máy chủ (không lưu trong trình duyệt).
3. Xem số **lượt mở trang**, số **trình duyệt đồng ý thống kê**, số **học sinh đã nộp bài (ước lượng bằng tên + lớp)**, số **lượt nộp bài** và danh sách gần nhất.
4. Nhấn **CSV** để tải dữ liệu tổng hợp.

Phần thống kê **không đồng nghĩa số người thực tế chính xác tuyệt đối**. Một người có thể dùng nhiều trình duyệt; học sinh có thể nhập tên khác hoặc trùng tên; lượt truy cập là tổng số lần mở trang. Hệ thống chỉ thống kê trình duyệt có đồng ý theo dõi thiết bị. Các kết quả gửi lên từ trình duyệt chưa có cơ chế giám thị/chống sửa điểm phía máy chủ, phù hợp để hỗ trợ học tập, **không dùng làm hệ thống thi chính thức**.

### Bảo vệ dữ liệu học sinh

- Máy chủ lưu tên, lớp, dạng bài, điểm, thời gian và kết quả đúng/sai các ý; không lấy địa chỉ IP vào cơ sở dữ liệu ứng dụng.
- Cơ sở dữ liệu SQLite tự tạo tại `du_lieu_may_chu/hoa10.sqlite3` trên máy chủ. Cần sao lưu định kỳ, quản lý quyền truy cập thư mục và xóa dữ liệu theo quy định của đơn vị.
- Báo cáo nhiều học sinh yêu cầu mật khẩu giáo viên trên máy chủ. Việc chuyển vai trò trong HTML **không** thay thế phân quyền máy chủ.
- Chỉ triển khai máy chủ demo trên mạng trường nội bộ tin cậy; nếu đưa ra Internet, cần cấu hình HTTPS, xác thực/chống tấn công và chính sách bảo vệ dữ liệu phù hợp trước khi sử dụng. **Mật khẩu truyền qua HTTP không được mã hóa trên đường truyền.**

## 4. Số liệu và giới hạn

- 9 tài liệu Word không trùng được giữ trong thư mục `TaiLieuGoc/` của ZIP.
- Các câu Đúng/Sai được xây dựng theo chủ đề từ tài liệu; không phải câu hỏi nguyên văn lấy từ Word. Giáo viên nên duyệt trước khi dùng đánh giá chính thức.
- 140 câu trắc nghiệm là ngân hàng đã được biên soạn từ phiên bản trước, không phải toàn bộ 318 mục câu nguồn đều được xác thực.
- Không có đồng bộ trực tuyến cho **chỉnh sửa ngân hàng hoặc bài giảng giáo viên** giữa nhiều máy. Các chỉnh sửa này lưu trên máy giáo viên; cần xuất JSON và nhập ở máy khác nếu muốn dùng chung. Máy chủ chỉ tổng hợp lượt truy cập và kết quả nộp bài.

## 5. Tệp trong bộ ZIP

- `index.html`: WebApp một tệp tự chứa, dùng cả ngoại tuyến và qua máy chủ.
- `server.py`: máy chủ thống kê nhiều thiết bị (Python/SQLite).
- `DATA/`: tệp JSON bảng nguyên tố, câu hỏi, Đúng/Sai, kho câu nguồn và cấu hình trò chơi.
- `TaiLieuGoc/`: 9 tệp Word của chuyên đề.
- `SO_DO_TU_DUY_GOC.png`: sơ đồ tư duy từ học liệu gốc.
- `MA_NGUON/`: mã JavaScript/CSS và script dựng lại tệp HTML.
