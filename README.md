# last30days Web App

Ứng dụng web tối giản, hiện đại chạy cục bộ từ skill [`mvanhorn/last30days-skill`](https://github.com/mvanhorn/last30days-skill) — giúp bạn nhập chủ đề bất kỳ và xem bản tin tổng hợp 30 ngày qua từ **X (Twitter), TikTok, YouTube, Reddit, Instagram, Hacker News, Polymarket, GitHub & Web**.

## Tính năng chính

- **4 chế độ nghiên cứu:** Chủ đề đơn, **So sánh A vs B** (chạy song song), **Doanh nghiệp** (quét tín hiệu tuyển dụng/bằng sáng chế `--hiring-signals` & tự tìm đối thủ `--competitors`), và **Đang hot 30 ngày** (`--discover`).
- **Tích hợp đầy đủ X / Twitter & soi KOL/CEO (`--x-handle`):** Chọn nguồn `𝕏 Twitter` trực tiếp trên thanh lọc nguồn, hoặc nhập `@handle` (vd: `@elonmusk`, `@sama`) để theo dõi những gì KOL/CEO đang chia sẻ và cộng đồng phản hồi.
- **Tùy chọn nâng cao linh hoạt:** Chọn khung thời gian (`7 / 14 / 30 / 90 ngày`), góc nhìn báo cáo (`Cân bằng / Giám đốc / Creator / Kỹ thuật / ELI5`), **chọn AI ưu tiên** (`Tự động / Google Gemini 2.5 / OpenAI GPT-4o mini / xAI Grok`), soi `@handle` X, và kết hợp thư mục tài liệu cá nhân cục bộ (`--corpus`).
- **Giao diện tạp chí hiện đại (Sáng / Tối):** Sử dụng **Lucide Icons**, **Marked + DOMPurify**, font **Be Vietnam Pro & Newsreader**, hỗ trợ phím tắt `Ctrl+K` và `Esc`.
- **Phân tích trực quan chuyên sâu:**
  - Hộp **Đọc trong 10 giây** (tóm tắt AI tiếng Việt qua Gemini 2.5 Flash / OpenAI / xAI Grok với cơ chế tự fallback).
  - **Thước đo cảm xúc cộng đồng** (Tích cực / Trung lập / Lo ngại) + 3 thẻ **Xu hướng chính / Cơ hội / Rủi ro**.
  - **Điểm mâu thuẫn / Tranh cãi đa nguồn** & **Khuyến nghị hành động** 2 cột trực quan ngay trong tab Tổng quan.
  - **Biểu đồ SVG thuần** (tỷ trọng nguồn tin & nhịp độ thảo luận theo ngày).
  - **Trích dẫn cộng đồng** (Pull Quotes) và phân tách tab rõ ràng (*Tổng quan, Video, Thảo luận, Tất cả nguồn, Content Studio*).
- **Content Studio 1-click:** Biến báo cáo thành bài Facebook/LinkedIn, kịch bản TikTok 60s, hoặc Email điểm tin.
- **Chat đào sâu đa lượt (Context-Aware Q&A) & 3 câu hỏi gợi ý thông minh:** Giữ ngữ cảnh hội thoại nhiều lượt trên cùng báo cáo, tự sinh 3 chip câu hỏi gợi ý sát nội dung (có nút **Xóa chat**), không tốn credit tìm kiếm.
- **Xuất Slide thuyết trình & bảng Excel 1-click:**
  - **Slides:** Mở ngay bộ slide thuyết trình HTML giao diện tối (6–7 slide, điều hướng phím `← →`, in ra PDF 16:9).
  - **Excel (`.csv`):** Tải bảng số liệu chuẩn UTF-8 BOM hiển thị chuẩn tiếng Việt khi mở bằng Microsoft Excel.
  - Hỗ trợ đầy đủ cả **HTML độc lập** và **In / Lưu PDF** cho cả báo cáo trực tiếp lẫn lịch sử đã lưu.
- **So sánh biến động theo thời gian (Snapshot Diff):** So sánh 2 báo cáo trong Lịch sử để thấy ngay thay đổi cảm xúc cộng đồng, chủ đề mới nổi lên và chủ đề đã hạ nhiệt.
- **Bác sĩ chẩn đoán nguồn (`Doctor`):** Xem trực quan tình trạng các nguồn dữ liệu kèm hướng dẫn khắc phục và nút kiểm tra trực tiếp (`--probe`).
- **Quản lý API Key, Test trực tiếp & Kho Key dự phòng (Auto-Failover):** Nút **Test** kiểm tra sống từng API key kèm độ trễ (ms) và lý do chi tiết; lưu nhiều key dự phòng cho ScrapeCreators / Gemini / OpenAI / xAI và tự xoay vòng khi hết credit (`HTTP 402`).
- **Tiện ích quản lý:** Dịch nhanh sang tiếng Việt, Lọc & Sắp xếp, Tủ bài hay (**Bookmark**), **Watchlist** kèm lịch chạy tự động mỗi sáng (Windows Task Scheduler), **Lịch sử báo cáo** giao diện đẹp.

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

## Deploy lên Render (Miễn phí / 1-Click)

Repo đã tích hợp sẵn [`render.yaml`](render.yaml) và [`build.sh`](build.sh) để tự động tải engine `last30days-skill` + `yt-dlp` và cấu hình cổng `$PORT` trên Render.

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/tuanhoangspkt-cell/last30days-app)

### Các bước triển khai nhanh:
1. Bấm nút **Deploy to Render** ở trên (hoặc vào [dashboard.render.com](https://dashboard.render.com) → **New +** → **Blueprint** → chọn repo `tuanhoangspkt-cell/last30days-app`).
2. Điền các biến môi trường (Environment Variables):
   - **`GEMINI_API_KEY`** *(khuyên dùng)* — cho AI tóm tắt, cảm xúc, chat đào sâu & Content Studio.
   - **`SCRAPECREATORS_API_KEY`** *(khuyên dùng)* — cho TikTok, Instagram, Threads, YouTube.
   - **`APP_PASSWORD`** *(rất nên đặt để bảo vệ credit API của bạn)* — khi đặt mật khẩu, web sẽ yêu cầu đăng nhập Basic Auth (`admin` / mật khẩu bạn chọn).
   - **`OPENAI_API_KEY`**, **`XAI_API_KEY`** *(tùy chọn, có thể để trống)*.
3. Bấm **Apply** — Render tự build (~30 giây) và cấp URL `https://last30days-app.onrender.com`.

> **Lưu ý gói Render Free:** Ổ đĩa của gói miễn phí là ephemeral (reset khi redeploy) và web tự ngủ sau 15 phút không dùng (mất ~30s để đánh thức). Nếu muốn giữ lịch sử báo cáo lâu dài, nâng cấp gắn **Persistent Disk** và đặt biến `LAST30DAYS_DATA_DIR=/var/data`.
