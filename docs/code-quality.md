# Chất lượng script xử lý 3D

- Mỗi function mặc định tối đa 60 dòng, gồm comment và dòng trắng. Giá trị điều chỉnh nằm ở `code.maxFunctionLines` trong `project-standards.json`.
- Chia hàm theo trách nhiệm, không dồn nhiều câu lệnh vào một dòng để lách giới hạn. Quy tắc dòng không chứng minh code đã hết trùng lặp.
- Chỉ đọc source gốc; lưu bản tối ưu riêng. Script không bật tự động thực thi script nhúng trong bộ tải.
- Giữ báo cáo validator và SHA256 để xác định chính xác artifact đã kiểm tra.
- `npm run check` kiểm tra byte, cấu trúc GLB và Khronos Validator. Không tự lint Python hoặc kiểm tra toàn bộ chất lượng hình ảnh, rig và hiệu năng runtime.
- Kiểm tra Python bằng AST/linter phù hợp khi thay script; xem lại ảnh render sau khi đổi geometry, UV hoặc texture.
