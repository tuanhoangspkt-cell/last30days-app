# last30days Web App

Ứng dụng web tối giản, hiện đại chạy cục bộ từ skill [`mvanhorn/last30days-skill`](https://github.com/mvanhorn/last30days-skill) — giúp bạn nhập chủ đề bất kỳ và xem bản tin tổng hợp 30 ngày qua từ **TikTok, YouTube, Reddit, Instagram, Hacker News, Polymarket, GitHub & Web**.

## Tính năng chính

- **4 chế độ nghiên cứu:** Chủ đề đơn, **So sánh A vs B** (chạy song song), **Doanh nghiệp** (quét tín hiệu tuyển dụng/bằng sáng chế `--hiring-signals` & tự tìm đối thủ `--competitors`), và **Đang hot 30 ngày** (`--discover`).
- **Tùy chọn nâng cao linh hoạt:** Chọn khung thời gian (`7 / 14 / 30 / 90 ngày`), chọn góc nhìn báo cáo (`Cân bằng / Giám đốc / Creator / Kỹ thuật / ELI5`), và kết hợp thư mục tài liệu cá nhân cục bộ (`--corpus`).
- **Giao diện tạp chí hiện đại (Sáng / Tối):** Sử dụng **Lucide Icons**, **Marked + DOMPurify**, font **Be Vietnam Pro & Newsreader**, hỗ trợ phím tắt `Ctrl+K` và `Esc`.
- **Phân tích trực quan:**
  - Hộp **Đọc trong 10 giây** (hỗ trợ tóm tắt AI tiếng Việt qua Gemini hoặc OpenAI).
  - **Thước đo cảm xúc cộng đồng** (Tích cực / Trung lập / Lo ngại) + 3 thẻ **Xu hướng chính / Cơ hội / Rủi ro**.
  - **Biểu đồ SVG thuần** (tỷ trọng nguồn tin & nhịp độ thảo luận theo ngày).
  - **Trích dẫn cộng đồng** (Pull Quotes) và phân tách tab rõ ràng (*Tổng quan, Video, Thảo luận, Tất cả nguồn, Content Studio*).
- **Content Studio 1-click:** Biến báo cáo thành bài Facebook/LinkedIn, kịch bản TikTok 60s, hoặc Email điểm tin.
- **Hỏi đáp tiếp (Follow-up Q&A):** Đặt câu hỏi sâu hơn trên dữ liệu vừa tìm được mà không tốn thêm credit.
- **So sánh biến động theo thời gian (Snapshot Diff):** So sánh 2 báo cáo trong Lịch sử để thấy ngay thay đổi cảm xúc cộng đồng, chủ đề mới nổi lên và chủ đề đã hạ nhiệt.
- **Bác sĩ chẩn đoán nguồn (`Doctor`):** Xem trực quan tình trạng 31 nguồn dữ liệu kèm hướng dẫn khắc phục và nút kiểm tra trực tiếp (`--probe`).
- **Kho API Key dự phòng tự xoay vòng (Auto-Failover):** Lưu nhiều key ScrapeCreators / Gemini / OpenAI và tự động chuyển key kế tiếp khi gặp lỗi hết credit (`HTTP 402`).
- **Tiện ích quản lý:** Dịch nhanh sang tiếng Việt, Lọc & Sắp xếp, Tủ bài hay (**Bookmark**), **Watchlist** kèm lịch chạy tự động mỗi sáng (Windows Task Scheduler), **Lịch sử báo cáo** giao diện đẹp, Xuất **HTML / PDF**.

## Yêu cầu

- Python `3.12+` (không cần `pip install` thư viện ngoài — chỉ dùng thư viện chuẩn của Python).
- Đã cài đặt [`mvanhorn/last30days-skill`](https://github.com/mvanhorn/last30days-skill) tại `~/.gemini/config/skills/last30days` (hoặc đặt repo skill ở đường dẫn tương ứng trong `SKILL_SCRIPT_CANDIDATES` của `server.py`).

## Cách chạy

### Windows (1-click)
Double-click file `run_app.bat`.

### Dòng lệnh
```bash
python server.py
```

Ứng dụng sẽ tự mở trên trình duyệt tại `http://127.0.0.1:8765`.
