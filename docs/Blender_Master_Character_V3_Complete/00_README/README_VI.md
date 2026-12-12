# BLENDER MASTER CHARACTER V3 — COMPLETE
Gói ảnh + prompt triển khai model. Không phải model đã dựng.

## Bắt đầu
1. Giải nén toàn bộ, giữ nguyên đường dẫn. Đọc `03_Character_Lock/LOCK.md` và `02_Reference_Images/IMAGE_INDEX.csv`.
2. Mở `01_Master_Instruction/MASTER_PROMPT.txt`, gửi cùng LOCK và các ảnh đúng công đoạn cho AI Agent có khả năng chạy Blender hoặc cho người dựng hình. Không phải mọi chatbot đều đọc ZIP hay chạy Blender.
3. Nếu làm thủ công, dùng ảnh `02_Reference_Images/01_Master/01_Master_01_LOCKED.png` làm thiết kế chuẩn; ảnh `00_Original_Photo.png` là nguồn thật duy nhất trong gói. Dùng các ảnh 000/090/180 để dựng silhouette, tự cân chỉnh trục và kích thước; ảnh AI không phải bản vẽ đo lường.
4. Thực hiện các prompt từ 04 đến 20; mỗi công đoạn gửi kèm LOCK, ảnh cần dùng và file .blend phiên bản gần nhất. Không dùng tất cả ảnh biến thể như chuẩn đồng thời. Nếu dùng AI sinh thêm ảnh, dùng Negative Prompt.
5. Script tùy chọn tại `21_Blender_Python/`: hỗ trợ nhập ảnh tham chiếu, thiết lập đơn vị và kiểm kê scene. Không sinh model tự động. Xem hướng dẫn chạy trước khi dùng.
6. Lưu kết quả thực tế tại `23_Output/` (các thư mục trống có README). Chỉ đánh dấu hoàn thành khi có file thật và đã kiểm tra.

## Thông số
Nam 1,75 m, nữ 1,67 m (chiều cao chân trần do người dùng chọn); chênh 0,08 m; semi-realistic; A-pose; advanced body/facial rig, tóc và vải; BLEND + GLB/GLTF. Bảng 1 nam trái, nữ phải là chuẩn thiết kế duy nhất. Ảnh gốc xác minh phần nhìn thấy; nếu mâu thuẫn với bảng 1, ghi log, không tự thay đổi thiết kế.

## Giới hạn
121 PNG gồm cả ảnh nguyên bản và ảnh cắt; không phải 121 ảnh thực độc lập. Các ảnh kỹ thuật tổng hợp có ô nhỏ, chữ/số sai và khác thiết kế váy; chưa đủ 12 biểu cảm và 15 viseme riêng chuẩn xác cho từng nhân vật; không có PBR maps thật, dữ liệu scan, video đã trích hay ảnh báo chí bổ sung đã kiểm chứng. Mặt sau áo/váy, giày, lớp vải, vị trí hoa khuất là mô phỏng. Không lấy số đo ngoài chiều cao từ poster làm dữ liệu thật. Không có .blend/.glb/.gltf hoàn chỉnh. Script Python được kiểm tra cú pháp, chưa chạy Blender trong môi trường này. Thông số hiệu năng và rig là đề xuất, điều chỉnh theo máy đích.

Ảnh tham chiếu có thể thuộc quyền của bên thứ ba; kiểm tra quyền sử dụng hình ảnh/thiết kế nếu phát hành thương mại.
