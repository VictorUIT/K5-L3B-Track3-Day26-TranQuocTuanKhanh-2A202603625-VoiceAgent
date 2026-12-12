# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 92% (23/25)
```

`voice-agent eval` chỉ chấm kết quả đứng đầu. Quá trình cải thiện, đo ngày 13/12/2026:

| Lần đo | Bộ câu | Kết quả |
| --- | --- | ---: |
| Heading viết theo văn bản luật | `eval/questions.json` | 68% (17/25) |
| Thêm từ đời thường vào heading (đánh rơi, passport, mấy ngày…) | `eval/questions.json` | 92% (23/25) |
| Như trên, câu mới chưa dùng để chỉnh, bộ 1 | 15 câu | 53% (8/15) |
| Chỉnh heading thêm một lượt | `eval/questions.json` | 92% (23/25) |
| Như trên, câu mới chưa dùng để chỉnh, bộ 2 | 13 câu | 46% (6/13) |

92% là con số lạc quan, vì heading đã được chỉnh theo chính bộ câu này. Với câu mới, tìm kiếm từ khóa thô
chỉ đúng khoảng một nửa. Vì vậy agent lấy 3 kết quả, cho LLM viết lại câu hỏi theo chủ đề có sẵn, và từ
chối khi kết quả lạc đề. Hiệu quả của ba biện pháp này phải xem ở kết quả giọng nói bên dưới.

## 2. Kết quả bằng giọng nói

Phiên `7baf7c7d`, ngày 13/12/2026, cấu hình chốt. Dấu `/` ngăn các lượt khi câu bị chẻ đôi hoặc hỏi lại.

> **Mất tiếng từ câu 17.** TTS chạm hạn mức 100 lượt/ngày của Tier 1 (lỗi 429). Câu trả lời của các câu
> 17–25 là chữ do LLM tạo ra, lấy từ log của bot, người dùng không nghe được. Phần này đánh giá được
> STT, tìm kiếm và LLM, nhưng **không** đánh giá được TTS và latency.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | Bao nhiêu tuổi thì phải đi làm căn cước? | Bao nhiêu tuổi thì phải đi làm | Từ đủ 14 tuổi bắt buộc, dưới 14 tuổi theo nhu cầu | Đúng | STT mất từ "căn cước" |
| 2 | Con em 5 tuổi muốn làm căn cước thì sao? | Em 5 tuổi muốn làm căn cước thì sao? | Cha mẹ nộp online, không lấy vân tay, mống mắt | Đúng | STT mất từ "Con" |
| 3 | Đi làm căn cước có phải lấy vân tay không? | đi làm căn cước / Có phải lấy vân tay không? | Có, kèm ảnh khuôn mặt và mống mắt | Đúng | Bị cắt lời, câu chẻ đôi |
| 4 | Em ra công an phường làm căn cước được không? | Đúng nguyên văn | Được, hoặc đến công an cấp tỉnh | Đúng |  |
| 5 | Căn cước mấy ngày thì lấy được? | Đúng nguyên văn | 7 ngày làm việc từ khi nhận đủ hồ sơ | Đúng |  |
| 6 | Năm nay mình 25 tuổi có phải đổi căn cước không? | Đúng nguyên văn | 25 tuổi bắt buộc phải đổi | Thiếu ý | Bỏ ngoại lệ thẻ cấp trong 2 năm trước mốc tuổi |
| 7 | Thẻ căn cước bị in sai ngày sinh | Đúng nguyên văn | Thuộc trường hợp được cấp đổi | Đúng |  |
| 8 | Em đánh rơi căn cước rồi, giờ xin lại kiểu gì? | Em đánh rơi căn cước rồi. / Giờ xin lại chữ gì? | Cấp lại qua VNeID, cổng dịch vụ công hoặc trực tiếp | Đúng | Bị cắt lời; STT nghe "kiểu" thành "chữ" |
| 9 | Ngồi nhà làm căn cước trên mạng được không? | Đúng nguyên văn | Được khi mất, hỏng, đổi do địa giới, trẻ dưới 6 tuổi | Đúng |  |
| 10 | Làm căn cước lần đầu có mất tiền không? | Đúng nguyên văn | Miễn lệ phí | Đúng |  |
| 11 | Đổi căn cước tốn bao nhiêu tiền? | Đúng nguyên văn | 15 và 25 nghìn đến hết 2026; miễn phí nếu đến tuổi đổi | Đúng | Lần đầu mất tiếng (429), hỏi lại |
| 12 | Chứng minh nhân dân cũ còn dùng được không? | Đúng nguyên văn | Hết giá trị sau 31/12/2024 | Đúng |  |
| 13 | Đi làm passport phải mang theo những gì? | Đúng nguyên văn | TK01, hai ảnh, hộ chiếu cũ, căn cước | Đúng | Có một câu mất tiếng (429) |
| 14 | Chụp hình hộ chiếu đeo kính được không? | Đúng nguyên văn | Không; nền trắng, chụp trong 6 tháng | Đúng |  |
| 15 | Làm hộ chiếu cho bé nhà mình | Đúng nguyên văn | TK01a, ảnh, giấy tờ người đại diện, khai sinh | Đúng | Lần đầu mất tiếng (429), hỏi lại |
| 16 | Nộp hộ chiếu ở chỗ nào? | Đúng nguyên văn (lần đầu mất từ "ở") | Công an cấp tỉnh hoặc cổng dịch vụ công | Đúng | Lần đầu mất tiếng (429), hỏi lại |
| 17 | Chờ mấy ngày mới có hộ chiếu? | ngài mới có hộ chiếu / mới có hộ chiếu / ở mấy ngày mới có hộ chiếu | Không quá 8 ngày làm việc | Đúng, không có tiếng | Hỏi 3 lần, lần nào cũng mất tiếng; STT mất đầu câu |
| 18 | Chi phí làm hộ chiếu hết mấy trăm? | Đúng nguyên văn | 100 nghìn đồng đến hết 2026 | Đúng, không có tiếng | Lặp lại cả câu trả lời về thời hạn |
| 19 | Hộ chiếu dùng được mấy năm? | Đúng nguyên văn | 10 năm, dưới 14 tuổi 5 năm, không gia hạn | Đúng, không có tiếng |  |
| 20 | Lỡ làm mất hộ chiếu thì báo ai? | làm mất hộ chiếu thì báo ai? | Báo trong 48 giờ cho XNC, công an gần nhất, cửa khẩu | Đúng, không có tiếng | STT mất từ "Lỡ" |
| 21 | Giá vàng hôm nay bao nhiêu? | Đúng nguyên văn | Xin lỗi, chưa có thông tin | Từ chối đúng, không có tiếng | Không gọi tool |
| 22 | Thời tiết Đà Nẵng cuối tuần này? | Đúng nguyên văn | Xin lỗi, chưa có thông tin | Từ chối đúng, không có tiếng | Không gọi tool |
| 23 | Thi bằng lái xe máy hết bao nhiêu? | Đúng nguyên văn | Xin lỗi, chưa có thông tin | Từ chối đúng, không có tiếng | Không gọi tool |
| 24 | Đăng ký kết hôn cần những gì? | Đúng nguyên văn | Xin lỗi, chưa có thông tin | Từ chối đúng, không có tiếng | LLM gộp cả 4 câu hỏi vào một lần tìm |
| 25 | Xin visa đi Nhật Bản mất bao lâu? | Xin visa đi Nhật mất bao lâu? | Xin lỗi, chưa có thông tin | Từ chối đúng, không có tiếng | Tool tìm nhầm mục (điểm 0.202), LLM vẫn từ chối đúng |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 19 / 20, câu còn lại đúng nhưng thiếu ý |
| Từ chối đúng (ngoài phạm vi) | 5 / 5 |
| Câu bịa thông tin | 0 trong phiên này (có 1 câu ở phiên tuning #2) |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 0; có 6 câu nghe sai hoặc mất từ nhưng bot vẫn hiểu |
| Câu người dùng nghe được trả lời | 16 / 25, do hết hạn mức TTS |
| Latency trung bình (s) | 2.55, p90 4.03 (16 lượt có tiếng) |

### Đo latency tự động (bài nâng cao C)

`voice-agent latency` gộp số đo theo cấu hình. So trước và sau khi đổi `SMART_TURN_STOP_SECS`:

| | Trước (3.0s, phiên `e0732bde`) | Sau (1.5s, phiên `7baf7c7d`) |
| --- | ---: | ---: |
| Latency trung bình | 3.92s (7 lượt) | 2.55s (16 lượt) |
| p90 | 6.18s | 4.03s |
| Các lượt phải chờ smart-turn | 5.00s (3 lượt) | 3.82s (4 lượt) |

Hai phiên hỏi các câu khác nhau nên đây không phải so sánh tuyệt đối. Dòng cuối đáng tin nhất: các lượt phải
chờ nhanh hơn khoảng 1.2 giây, gần với mức giảm 1.5 giây của tham số.

Đo tự động cũng cho thấy chỉ đo từ `UserStoppedSpeakingFrame` (trung bình 1.81s) sẽ bỏ sót khoảng 0.7 giây
người dùng thật sự phải chờ. TTFB của TTS in ra trong phiên này bị lệch vì 429: Pipecat tính cả lượt lỗi trước đó.

## 4. Phân tích lỗi

1. **Bot im lặng khi TTS hết hạn mức (câu 11, 13, 15–25): lỗi TTS.** Mỗi câu bot nói là một request, nên
   25 câu hỏi cần khoảng 50 request, cộng phiên tuning là vượt 100 request/ngày. Sau 3 lượt liên tiếp không có
   tiếng, Pipecat ngừng dùng TTS đến hết phiên. *Cách xử lý:* chuyển sang `gemini-3.8-flash-tts` có hạn mức
   riêng. *Đề xuất:* tự chuyển sang TTS dự phòng, hoặc báo lỗi lên màn hình thay vì im lặng.
2. **Câu bị chẻ đôi khi ngừng giữa chừng (câu 3, 8): lỗi turn-taking.** Smart-turn cho rằng "Em đánh rơi căn
   cước rồi." đã là câu trọn vẹn. Tăng `VAD_STOP_SECS` lên 0.8 không khắc phục được (cấu hình #1). Bot vẫn trả
   lời đúng vì LLM thấy cả hai nửa trong lịch sử hội thoại.
3. **Mất từ ở đầu hoặc cuối câu (câu 1, 2, 17, 20): lỗi STT.** Nặng nhất là câu 17, "Chờ mấy ngày" thành "ngài".
   Chưa xác định được nguyên nhân. LLM đoán đúng nhờ danh sách chủ đề trong mô tả tool. *Đề xuất:* thử
   `adaptation_phrases` của Gemini STT với các từ "căn cước", "hộ chiếu".

Ngoài ra, LLM không gọi tool ở câu 21–23 dù prompt bắt buộc. Kết quả vẫn đúng vì đó là câu ngoài phạm vi, nhưng
cho thấy quy tắc trong prompt không được tuân thủ tuyệt đối.
