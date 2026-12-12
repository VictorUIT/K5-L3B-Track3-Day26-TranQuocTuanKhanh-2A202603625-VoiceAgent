# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Tran Quoc Tuan Khanh - 2A202603625
- Lớp (L3A / L3B): L3B
- Domain đã chọn: Thủ tục căn cước và hộ chiếu phổ thông

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: https://drive.google.com/file/d/1pQvSKXvkCeeliIPMx076zbxvTgVIDZFD/view?usp=sharing

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| Claude Code | Tra cứu nguồn và soạn `knowledge/faq.md`, `eval/questions.json` |
| Claude Code | Code và test bài nâng cao C: `observers.py`, `latency.py`, lệnh `voice-agent latency`; sửa prompt và mô tả tool |
| Claude Code | Thêm provider Gemini cho STT, LLM, TTS |
| Claude Code | Thêm tham số `SMART_TURN_STOP_SECS`, sửa lỗi bot crash khi khởi động trên Windows |
| Claude Code | Đọc log các phiên người nộp tự hỏi bằng giọng nói, tổng hợp số liệu và soạn `ARCHITECTURE.md`, `docs/EVALUATION.md` |

Không dùng AI thì ghi "Không sử dụng".
