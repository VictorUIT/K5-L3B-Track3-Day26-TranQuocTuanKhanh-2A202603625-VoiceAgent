# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

Mô tả luồng từ âm thanh người dùng đến âm thanh trả lời, gồm transport, VAD, STT, LLM, tool,
TTS và nơi ghi transcript. Sửa sơ đồ nếu bạn thay đổi pipeline.

```text
Mic ─► WebRTC ─► VAD ─► STT ─► LLM ◄──► search_knowledge
                                │
Loa ◄── WebRTC ◄──────── TTS ◄──┘
```

**Domain:** thủ tục căn cước và hộ chiếu phổ thông, theo quy định có hiệu lực đến 13/12/2026.
**Người dùng:** người dân muốn hỏi nhanh trước khi đi làm thủ tục.
**Phạm vi:** đối tượng, hồ sơ, nơi nộp, thời hạn, lệ phí, cấp đổi, cấp lại, mất giấy tờ, căn cước điện tử.
**Ngoài phạm vi:** giấy tờ khác (bằng lái, khai sinh, visa, tạm trú…) và mọi chủ đề còn lại → từ chối.

Âm thanh từ trình duyệt đi qua WebRTC vào pipeline (`bot.py`). Silero VAD và smart-turn xác định lúc
người dùng nói xong, STT chuyển thành chữ, LLM gọi `search_knowledge` rồi trả lời, TTS đọc câu trả lời.
Lời thoại và latency từng lượt được ghi vào `logs/transcript-<session>.jsonl`. `LatencyObserver`
(`observers.py`) chỉ quan sát frame, không nằm trong luồng xử lý nên không làm chậm câu trả lời.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | TODO | TODO | TODO |
| LLM | TODO | TODO | TODO |
| TTS | TODO | TODO | TODO |
| VAD / turn-taking | TODO | TODO | TODO |
| Knowledge base | 25 mục; nguồn ghi ở đầu `knowledge/faq.md` | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Mục đúng nằm trong top 3 với 20/20 câu eval trong phạm vi, nhưng chỉ đứng đầu ở 19/20 câu. Ngưỡng 0.25 bắt đầu bỏ sót câu đúng |

## 3. Grounding và an toàn

- **System prompt** (`prompts.py`) bắt buộc gọi `search_knowledge` trước mọi câu hỏi kiến thức, chỉ dùng
  thông tin tool trả về, tối đa 3 câu ngắn, không markdown. Chào hỏi và cảm ơn thì không cần gọi tool.
- **`found=false`:** tool trả về danh sách rỗng, agent nói chưa có thông tin và gợi ý chủ đề khác.
- **`found=true` nhưng lạc đề:** tìm theo từ khóa có thể khớp nhầm. Ví dụ "làm giấy khai sinh cho con ở
  đâu" khớp mục hộ chiếu trẻ em vì chung từ "làm", "khai sinh", "con". Prompt yêu cầu từ chối như `found=false`.
- **Văn nói khác tài liệu:** mô tả tool liệt kê các chủ đề (`knowledge_tool_schema(kb)`), để LLM viết lại
  "passport", "xài", "rớt mất" thành từ có trong tài liệu trước khi tìm.
- **Dữ liệu có thời hạn:** LLM không biết ngày hiện tại, nên mục lệ phí ghi rõ mức trước và sau 31/12/2026.
- **Log** chỉ có lời thoại, tham số tuning và số đo; không ghi âm thanh hay API key. `logs/` không được commit.

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot (bấm giờ hoặc đọc TTFB
trong log). Mỗi cấu hình hỏi cùng ≥ 5 câu.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`) | TODO | TODO | TODO | TODO |
| 1 | TODO | TODO | TODO | TODO | TODO |
| 2 | TODO | TODO | TODO | TODO | TODO |
| 3 | TODO | TODO | TODO | TODO | TODO |

Kết luận cấu hình chốt và trade-off: TODO

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | TODO |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | TODO |
| Người dùng ngắt lời | TODO | TODO |
| Provider lỗi 401/429/timeout | TODO | TODO |
| Người dùng im lặng lâu | TODO | TODO |

## 6. Reproducibility

TODO: phiên bản Python, `pipecat-ai`, model, lệnh chạy, phần cứng/mạng khi đo latency.
