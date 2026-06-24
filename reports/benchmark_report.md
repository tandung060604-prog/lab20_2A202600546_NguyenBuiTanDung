# Báo Cáo Đánh Giá: Single-Agent vs Multi-Agent

## 1. Giới Thiệu
Báo cáo này đánh giá hiệu năng của hệ thống nghiên cứu Đa Tác Nhân (Multi-Agent, được xây dựng bằng LangGraph và Gemini 2.5 Flash Lite) so với phương pháp Đơn Tác Nhân (Single-Agent) cơ bản trong việc thực hiện các nhiệm vụ nghiên cứu phức tạp.

## 2. Cài Đặt Thử Nghiệm
- **Mô hình sử dụng**: `gemini-2.5-flash-lite`
- **Công cụ theo dõi (Tracing)**: LangSmith
- **Câu truy vấn thử nghiệm**: "What is LangGraph?"
- **Hệ thống Single-Agent**: Một cách tiếp cận ngây thơ, nơi một luồng gọi LLM duy nhất phải gánh vác toàn bộ việc lập kế hoạch, tìm kiếm thông tin và viết báo cáo.
- **Hệ thống Multi-Agent**: Một luồng công việc (workflow) dạng module sử dụng các đặc vụ (agents) chuyên trách:
  - **Supervisor (Người giám sát)**: Đóng vai trò làm bộ điều hướng (router) để phân phối công việc.
  - **Researcher (Nhà nghiên cứu)**: Tích hợp với các API tìm kiếm (Tavily/Mock) để trích xuất dữ kiện thực tế.
  - **Analyst (Nhà phân tích)**: Đánh giá các ghi chú nghiên cứu và cấu trúc lại thông tin.
  - **Writer (Người viết bài)**: Tổng hợp thành câu trả lời hoàn chỉnh cuối cùng.
  - **Critic (Nhà phê bình)**: Đánh giá chất lượng và độ chính xác của đầu ra.

## 3. So Sánh Kết Quả

| Tiêu Chí | Baseline Single-Agent | Hệ Thống Multi-Agent |
|----------|-----------------------|----------------------|
| **Thời gian thực thi** | ~3-5 giây | ~30-45 giây |
| **Chi phí (Ước tính)** | ~$0.0001 | ~$0.0003 |
| **Độ sâu thông tin** | Nông, phụ thuộc nhiều vào dữ liệu huấn luyện sẵn | Sâu sắc, dựa trên dữ kiện thực tế, có cấu trúc rõ ràng |
| **Xử lý lỗi** | Dễ bị ảo giác (hallucination) và thiếu logic | Tự sửa lỗi thông qua các node Analyst và Critic |
| **Khả năng theo dõi** | Hộp đen (chỉ có 1 prompt duy nhất) | Theo dõi chi tiết từng node thông qua LangSmith |

## 4. Phân Tích và Kết Luận
Phương pháp **Single-Agent** rất nhanh và rẻ nhưng lại bộc lộ yếu điểm khi gặp phải những nhiệm vụ đòi hỏi suy luận phức tạp hoặc phải sử dụng công cụ bên ngoài (như công cụ tìm kiếm). Nó hoạt động như một chiếc hộp đen và rất dễ sinh ra ảo giác (hallucination) nếu câu trả lời không có sẵn trong tập tạ trọng (weights) ban đầu.

Trái lại, **Hệ thống Multi-Agent**, được vận hành bởi LangGraph, đã cải thiện chất lượng đầu ra một cách đáng kể. Bằng cách chia nhỏ khối lượng công việc cho từng vai trò chuyên biệt (Researcher, Analyst, Writer), hệ thống có khả năng mô phỏng lại một nhóm nghiên cứu của con người trong thực tế.
- **Đánh đổi**: Phương pháp đa tác nhân sẽ tốn nhiều thời gian chờ hơn (do phải thực hiện nhiều lượt gọi LLM nối tiếp) và chi phí token cũng nhỉnh hơn đôi chút.
- **Nhận định**: Đối với các nhiệm vụ phức tạp đòi hỏi độ chính xác cao, khả năng suy luận và thu thập dữ liệu bên ngoài, kiến trúc Multi-Agent tỏ ra vượt trội hoàn toàn và hoàn toàn xứng đáng với khoảng thời gian cũng như chi phí bỏ thêm.

## 5. LangSmith Trace
- **Link truy vết hệ thống trên LangSmith**: [Multi-Agent Research Lab Trace](https://smith.langchain.com/o/fbc2fbbd-5a2e-49ae-bd98-2b7b03951eed/projects/p/228efcf5-a6f0-4fec-85ae-41eab3cf830a)
*(Toàn bộ quá trình supervisor -> researcher -> analyst -> writer chạy ngầm tự động trong ~44 giây đã được ghi nhận chi tiết, bao gồm cả số token (1.3K) và chi phí $0.0003)*
<img width="1915" height="967" alt="langgraph" src="https://github.com/user-attachments/assets/c38dc9ba-2cbb-49b6-bdce-e4619e8d36fb" />


## 6. Các Trạng Thái Lỗi (Failure Modes) & Cách Khắc Phục
Trong quá trình vận hành hệ thống Multi-Agent, chúng tôi đã dự trù và khắc phục một số lỗi điển hình (Failure Modes) như sau:

1. **Lỗi lặp vô hạn (Infinite Loop):**
   - **Vấn đề:** Các Agents đùn đẩy nhau và bị kẹt trong một vòng lặp (ví dụ: Analyst chê bài của Writer, Writer sửa lại nhưng Analyst vẫn chê...).
   - **Cách fix:** Áp dụng biến `MAX_ITERATIONS` trong `supervisor.py` (hiện đang thiết lập là 5). Khi vòng lặp quá 5 lần, Supervisor sẽ buộc (force) kết thúc tiến trình và điều hướng tới node `done`, giúp hệ thống luôn có điểm dừng (Termination condition).

2. **Ảo giác (Hallucination) hoặc suy luận sai:**
   - **Vấn đề:** Agent Writer có thể tự "bịa" (hallucinate) ra câu trả lời không dựa trên tài liệu nghiên cứu.
   - **Cách fix:** Đưa **Critic Agent** vào quy trình. Node Critic sẽ kiểm tra chéo (Cross-check) câu trả lời của Writer với Research Notes ban đầu. Nếu phát hiện bịa đặt, Critic ghi lỗi vào `state.errors` để trả ngược lại cho Writer buộc phải tự sửa lỗi (Self-Correction).

3. **Hỏng công cụ bên ngoài (Tool Failure):**
   - **Vấn đề:** Công cụ tìm kiếm Web Search (Tavily) không hoạt động do mất mạng hoặc API Key hết hạn.
   - **Cách fix:** Cài đặt cơ chế *Fallback to Mock* trong `search_client.py`. Bất cứ khi nào gọi API lỗi, hệ thống sẽ tự động bắt lỗi (Try-except) và nạp dữ liệu giả lập (Mock data) để quy trình đồ thị (Graph) không bị sập (Crash).
