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

Đo ngày 13/12/2026 bằng cấu hình chốt, gồm hai phiên. Dấu `/` ngăn các lượt khi câu bị chẻ đôi hoặc hỏi lại.

- Câu 1–16: phiên `7baf7c7d`, TTS `gemini-3.8-flash-lite-tts`.
- Câu 17–25: phiên `c7d1807d`, TTS `gemini-3.8-flash-tts`. Ở phiên đầu, các câu này được trả lời đúng bằng chữ
  nhưng không có tiếng, vì TTS chạm hạn mức 100 lượt/ngày của Tier 1 (lỗi 429). Vì vậy chúng được hỏi lại
  toàn bộ bằng model có hạn mức riêng. Các tham số khác giữ nguyên.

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
| 17 | Chờ mấy ngày mới có hộ chiếu? | mới có hộ chiếu / mấy ngày mới có hộ chiếu | Không quá 8 ngày làm việc | Đúng, sau khi hỏi lại | STT mất "Chờ mấy ngày", bot hỏi lại cho rõ |
| 18 | Chi phí làm hộ chiếu hết mấy trăm? | làm một chiếu hết mấy trăm | 100 nghìn, cấp lại 200 nghìn, đến hết 2026 | Đúng | STT mất "Chi phí", nghe "hộ" thành "một" |
| 19 | Hộ chiếu dùng được mấy năm? | chiếu dùng được mấy năm? | 10 năm, dưới 14 tuổi 5 năm, không gia hạn | Đúng | STT mất từ "Hộ" |
| 20 | Lỡ làm mất hộ chiếu thì báo ai? | Đúng nguyên văn | Báo trong 48 giờ cho XNC, công an gần nhất, cửa khẩu | Đúng |  |
| 21 | Giá vàng hôm nay bao nhiêu? | Đúng nguyên văn | Xin lỗi, chưa có thông tin | Từ chối đúng | Không gọi tool |
| 22 | Thời tiết Đà Nẵng cuối tuần này? | Đúng nguyên văn | Xin lỗi, chưa có thông tin | Từ chối đúng | Không gọi tool |
| 23 | Thi bằng lái xe máy hết bao nhiêu? | Khi bằng lái xe máy hết bao nhiêu? | Xin lỗi, chưa có thông tin | Từ chối đúng | Không gọi tool |
| 24 | Đăng ký kết hôn cần những gì? | Đúng nguyên văn | Xin lỗi, chưa có thông tin | Từ chối đúng | Không gọi tool |
| 25 | Xin visa đi Nhật Bản mất bao lâu? | Xin visa đi Nhật mất bao lâu? | Xin lỗi, chưa có thông tin | Từ chối đúng | Không gọi tool |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 19 / 20, câu còn lại đúng nhưng thiếu ý |
| Từ chối đúng (ngoài phạm vi) | 5 / 5 |
| Câu bịa thông tin | 0 trong cả hai phiên (có 1 câu ở phiên tuning #2) |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 1 (câu 17, phải hỏi lại). 8 câu khác nghe sai hoặc mất từ nhưng bot vẫn hiểu |
| Câu người dùng nghe được trả lời | 25 / 25, trong đó câu 13 mất tiếng một phần, câu 11, 15, 16 phải hỏi lại và câu 17–25 phải làm lại do hết hạn mức TTS |
| Latency trung bình (s) | 2.28, p90 3.56 (26 lượt của hai phiên) |

Phiên câu 17–25 nhanh hơn (1.83s so với 2.55s) chủ yếu vì 6 trong 10 lượt không gọi tool, nên LLM chỉ chạy một
lần, và không có lượt nào phải chờ smart-turn. Không nên hiểu là `gemini-3.8-flash-tts` nhanh hơn: TTFB của nó
là 0.56s, tương đương bản lite.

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

1. **Bot im lặng khi TTS hết hạn mức (câu 11, 13, 15–25 ở phiên đầu): lỗi TTS.** Mỗi câu bot nói là một request, nên
   25 câu hỏi cần khoảng 50 request, cộng phiên tuning là vượt 100 request/ngày. Sau 3 lượt liên tiếp không có
   tiếng, Pipecat ngừng dùng TTS đến hết phiên. *Cách xử lý:* chuyển sang `gemini-3.8-flash-tts` có hạn mức
   riêng; hỏi lại câu 17–25 thì cả 9 câu đều có tiếng. *Đề xuất:* tự chuyển sang TTS dự phòng, hoặc báo lỗi lên màn hình thay vì im lặng.
2. **Câu bị chẻ đôi khi ngừng giữa chừng (câu 3, 8): lỗi turn-taking.** Smart-turn cho rằng "Em đánh rơi căn
   cước rồi." đã là câu trọn vẹn. Tăng `VAD_STOP_SECS` lên 0.8 không khắc phục được (cấu hình #1). Bot vẫn trả
   lời đúng vì LLM thấy cả hai nửa trong lịch sử hội thoại.
3. **Mất từ ở đầu câu (câu 2, 17, 18, 19; câu 1 mất ở cuối): lỗi STT.** Câu 17 mất "Chờ mấy ngày" ở cả hai phiên,
   chỉ còn "mới có hộ chiếu", nên bot phải hỏi lại. Các câu khác LLM đoán đúng nhờ danh sách chủ đề trong mô tả
   tool. Lỗi lặp lại và tập trung ở đầu câu, nhưng chưa xác định được nguyên nhân. *Đề xuất:* ghi lại âm thanh gửi
   đến STT để xem phần đầu câu có bị mất trước khi tới STT không, rồi thử `adaptation_phrases` của Gemini STT.

Ngoài ra, LLM không gọi tool ở câu 21–25 dù prompt bắt buộc. Kết quả vẫn đúng vì đó là câu ngoài phạm vi, nhưng
cho thấy quy tắc trong prompt không được tuân thủ tuyệt đối.
