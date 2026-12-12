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

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | TODO | TODO | TODO | TODO | TODO |

Thêm dòng cho đủ bộ câu hỏi.

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO / TODO |
| Từ chối đúng (ngoài phạm vi) | TODO / TODO |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình (s) | TODO |

## 4. Phân tích lỗi

TODO: 3 lỗi đáng chú ý nhất, nguyên nhân (STT / retrieval / prompt / TTS) và cách đã sửa
hoặc đề xuất sửa.
