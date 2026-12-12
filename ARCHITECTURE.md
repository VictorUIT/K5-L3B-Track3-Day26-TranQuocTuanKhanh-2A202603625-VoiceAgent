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
| STT | Gemini `gemini-3.5-transcribe-live` | `AGENT_LANGUAGE=vi` | Streaming, TTFB trung bình 0.42s; dùng chung một key với LLM và TTS |
| LLM | Gemini `gemini-3.5-flash-lite` | `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300` | Nhanh hơn `gemini-3.6-flash` khoảng 0.6s mà không trả lời kém hơn (mục 4) |
| TTS | Gemini `gemini-3.8-flash-lite-tts` | `TTS_VOICE=Kore`, `TTS_INSTRUCTIONS` | TTFB khoảng 0.5s. Tier 1 giới hạn 100 lượt/ngày, hết lượt thì đổi sang `gemini-3.8-flash-tts` (hạn mức riêng) |
| VAD / turn-taking | Silero VAD + smart-turn v3 | `VAD_STOP_SECS=0.2`, `SMART_TURN_STOP_SECS=1.5` | Tăng VAD lên 0.8 làm chậm mà không bớt cắt lời; giảm thời gian chờ smart-turn từ 3 xuống 1.5 giây (mục 4) |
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

Đo ngày 13/12/2026 bằng `LatencyObserver`, mỗi cấu hình một phiên, hỏi bằng giọng nói cùng 5 câu. Câu 2
cố ý ngừng giữa chừng ("Em đánh rơi căn cước rồi… giờ xin lại kiểu gì?"). Số lượt có thể nhiều hơn 5 vì có
câu bị cắt hoặc phải hỏi lại. Xem lại số đo: `voice-agent latency logs/transcript-<session>.jsonl`.

- **Tổng**: từ lúc người dùng ngừng nói đến lúc bot phát tiếng, là độ trễ người dùng cảm nhận.
- **Xử lý**: từ lúc hệ thống chốt hết lượt đến lúc bot phát tiếng, gồm LLM, tool và TTS.
- **Chờ 3s**: số lượt smart-turn đoán người dùng chưa nói xong nên chờ đủ 3 giây im lặng.

| # | Thay đổi so với baseline | Latency TB (s) | p90 (s) | Xử lý TB (s) | Chờ 3s | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 0 | Baseline | 3.92 | 6.18 | 1.64 | 3/7 | 1 | 5/5 | Chậm thất thường do các lượt chờ 3 giây; một câu trả lời bị ngắt giữa chừng nên phải hỏi lại |
| 1 | `VAD_STOP_SECS=0.8` | 3.98 | 5.97 | 1.85 | 2/5 | 1 | 4/5 | Câu 2 vẫn bị cắt. Câu 1 đọc sai lệ phí cấp lại ("hai mươi mươi nghìn đồng") |
| 2 | `LLM_MODEL=gemini-3.6-flash` | 2.66 | 2.89 | 2.23 | 0/5 | 1 | 4/5 | Xử lý chậm nhất. Câu 2 thêm ý không có trong tài liệu ("không cần chuẩn bị giấy tờ gì thêm") |
| 3 | `LLM_MAX_TOKENS=150` | 1.91 | 2.37 | 1.48 | 0/7 | 3 | 5/5 | Câu 2 phải nói lại, câu 3 bị chẻ đôi |
| 4 | `SMART_TURN_STOP_SECS=1.5` | 2.26 | 3.19 | 1.83 | 0/5 | 2 | 5/5 | Câu 2 và 3 bị chẻ đôi nhưng bot vẫn trả lời đúng. Không gặp lượt nào smart-turn đoán chưa nói xong |

**Không nên so sánh thẳng cột Latency TB.** Lượt chờ 3 giây phụ thuộc cách ngắt giọng ở từng câu, và xảy ra
không đều giữa các phiên dù cấu hình 0, 2 và 3 có cùng tham số turn-taking. Chỉ tính các lượt có gọi tool và
không bị chờ 3 giây thì latency trung bình là 2.09s (#0), 2.80s (#1), 2.66s (#2), 2.15s (#3) và 2.46s (#4):

- `LLM_MAX_TOKENS=150` không nhanh hơn baseline. Con số 1.91s là nhờ phiên đó không gặp lượt chờ 3 giây nào.
- `VAD_STOP_SECS=0.8` chậm thêm khoảng 0.7s mà không hết bị cắt lời.
- `gemini-3.6-flash` chậm thêm khoảng 0.6s mà không trả lời đúng hơn.
- Nút thắt lớn nhất là 3 giây chờ của smart-turn. Tham số này vốn không có trong `.env`, nên được thêm vào
  và thử ở cấu hình 4.

- Phiên #4 không có lượt nào phải chờ smart-turn, nên **chưa chứng minh được** tham số này giúp nhanh hơn.

Mỗi cấu hình chỉ có 5–7 lượt của một người nói, nên chênh lệch vài phần mười giây có thể là ngẫu nhiên.

**Kết luận:** chốt cấu hình #4, tức baseline với `SMART_TURN_STOP_SECS=1.5`. Ba thay đổi còn lại đều không có
lợi: #1 và #2 chậm hơn và sai thêm một câu, #3 không nhanh hơn mà có nguy cơ cụt câu trả lời. #4 được chọn
theo cơ chế: mỗi lượt smart-turn đoán nhầm là chưa nói xong chỉ phải chờ 1.5 giây thay vì 3 giây, trong khi
các lượt khác không đổi. Đánh đổi là người dùng ngừng nghĩ lâu hơn 1.5 giây giữa câu sẽ bị cắt lời.
Phần đánh giá 25 câu trong `docs/EVALUATION.md` dùng cấu hình này.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Đạt, 5/5 câu ngoài phạm vi |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | Đạt. Ở phiên #3, STT nghe thành "Em đẫm đời chân cước rồi", bot nói chưa nghe rõ và hỏi lại |
| Người dùng ngắt lời | Bot dừng nói ngay và nghe câu mới | Đạt, có trong video demo (phiên `8ce65a4c`). Bot ngừng phát tiếng khoảng 0.01s sau khi phát hiện người dùng nói chen, rồi trả lời câu mới |
| Provider lỗi 401/429/timeout | Báo lỗi rõ ràng, không im lặng | Một phần. Key sai: `voice-agent check --online` báo "key bị từ chối". Hết lượt TTS (429): bot vẫn hiểu câu hỏi nhưng **im lặng**, lỗi chỉ hiện trong log. Timeout: chưa thử |
| Người dùng im lặng lâu | Bot chờ, không tự nói | Chưa kiểm tra có chủ đích |

## 6. Reproducibility

- Python 3.12.10, `pipecat-ai` 1.18.0, `google-genai` 3.9.0, Windows 11 Pro.
- Phần cứng: Intel Core i7-12800H, RAM 16 GB. Bot và trình duyệt chạy trên cùng máy; STT, LLM, TTS gọi qua Internet.
- Cài đặt: xem `README.md` mục 1. Lệnh chạy: `voice-agent run`.
- Cấu hình chốt: đúng như `.env.example`, chỉ cần điền `GEMINI_API_KEY`. Cấu hình #0 đến #3 dùng
  `SMART_TURN_STOP_SECS=3.0` và đổi đúng một biến ghi trong bảng ở mục 4.
