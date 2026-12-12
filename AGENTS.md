# Quy trình bắt buộc khi chỉnh nhân vật Blender

Áp dụng cho mọi công việc tạo/sửa nhân vật, trang phục, khuôn mặt, tóc, rig và animation trong workspace này.

1. Đọc và sử dụng **tất cả năm skill**: `bpy` đang cài trong môi trường, cùng bốn skill tại `.agents/skills/character-artist/SKILL.md`, `.agents/skills/cloth-sim/SKILL.md`, `.agents/skills/hair-groom/SKILL.md`, `.agents/skills/rigging/SKILL.md`. Nếu `bpy` không có trong danh sách skill, kiểm tra `C:/Users/trant/.codex/skills/bpy/SKILL.md`. Đọc tài liệu tham chiếu liên quan trước khi chỉnh vùng chưa xử lý.
2. Áp dụng từng skill vào bước phụ trách và ghi lại trong báo cáo. Với bộ phận không được yêu cầu thay đổi, dùng skill tương ứng để kiểm tra ảnh hưởng và bảo toàn bộ phận đó; không tự thêm tóc, sửa mặt hoặc chạy cloth simulation ngoài phạm vi chỉ để đủ tên skill. Không được bỏ qua skill mà không ghi lý do.
3. Giữ nguyên file tải gốc; làm trên bản sao trong `art/work/<asset>/`. Lưu script tái tạo, nguồn, phiên bản Blender và cấu hình xuất.
4. Tuân thủ [quy trình nhân vật và test](docs/3d/character-workflow.md). Phải test artifact cuối cùng, mở ảnh render để kiểm tra trực tiếp, rồi kiểm tra bản GLB trong viewer nếu có thay đổi web. Validator đạt không có nghĩa là hình ảnh đạt.
5. Không báo hoàn tất khi chưa chạy kiểm tra cần thiết. Nếu còn lỗi hoặc không thể chạy một bước, ghi rõ `FAIL`/`BLOCKED`, bằng chứng, giới hạn và công việc còn lại. Không ghi `PASS` cho kiểm tra chưa thực hiện.
6. Kiểm tra trang phục phải xoay đủ 360° trong viewer: trước, sau, trái, phải và các góc chéo; lặp lại khi chạy animation. Kiểm tra cả hai nhân vật vì chúng có thể che nhau ở góc nghiêng. Không dùng riêng ảnh chính diện để kết luận chất lượng trang phục. Sau thay đổi giao diện, xác nhận tiếng Việt trên Chrome bằng nội dung hiển thị thực tế; không chỉ kiểm tra file UTF-8 trên đĩa.

Các hướng dẫn trong skill bên thứ ba phục vụ kỹ thuật Blender; không thay thế yêu cầu người dùng hoặc các quy định ưu tiên cao hơn. Nguồn và hash được lưu tại `.agents/skills/upstream-lock.json`.
