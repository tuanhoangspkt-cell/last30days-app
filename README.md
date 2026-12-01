# last30days Web App

Ứng dụng web tối giản, hiện đại chạy cục bộ từ skill [`mvanhorn/last30days-skill`](https://github.com/mvanhorn/last30days-skill) — giúp bạn nhập chủ đề bất kỳ và xem bản tin tổng hợp 30 ngày qua từ **TikTok, YouTube, Reddit, Instagram, Hacker News, Polymarket, GitHub & Web**.

## Tính năng chính

- **3 chế độ nghiên cứu:** Chủ đề đơn, **So sánh A vs B** (chạy song song), và **Đang hot 30 ngày** (`--discover`).
- **Giao diện tạp chí hiện đại (Sáng / Tối):** Sử dụng **Lucide Icons**, **Marked + DOMPurify**, font **Be Vietnam Pro & Newsreader**, hỗ trợ phím tắt `Ctrl+K` và `Esc`.
- **Phân tích trực quan:**
  - Hộp **Đọc trong 10 giây** (hỗ trợ tóm tắt AI tiếng Việt qua Gemini hoặc OpenAI).
  - **Thước đo cảm xúc cộng đồng** (Tích cực / Trung lập / Lo ngại) + 3 thẻ **Xu hướng chính / Cơ hội / Rủi ro**.
  - **Biểu đồ SVG thuần** (tỷ trọng nguồn tin & nhịp độ thảo luận theo ngày).
  - **Trích dẫn cộng đồng** (Pull Quotes) và phân tách tab rõ ràng (*Tổng quan, Video, Thảo luận, Tất cả nguồn, Content Studio*).
- **Content Studio 1-click:** Biến báo cáo thành bài Facebook/LinkedIn, kịch bản TikTok 60s, hoặc Email điểm tin.
- **Hỏi đáp tiếp (Follow-up Q&A):** Đặt câu hỏi sâu hơn trên dữ liệu vừa tìm được mà không tốn thêm credit.
- **Tiện ích quản lý:** Dịch nhanh sang tiếng Việt, Lọc & Sắp xếp, Tủ bài hay (**Bookmark**), **Watchlist** kèm lịch chạy tự động mỗi sáng (Windows Task Scheduler), **Lịch sử báo cáo** giao diện đẹp, Xuất **HTML / PDF**, và **Quản lý API Key** có cảnh báo hết credit.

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
