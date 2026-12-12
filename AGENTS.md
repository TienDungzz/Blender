# Quy chuẩn làm việc bắt buộc cho AI Agent & lập trình viên

Áp dụng cho mọi công việc tạo/sửa nhân vật 3D, trang phục, khuôn mặt, tóc, rig, animation, hậu kỳ Blender và cập nhật giao diện Character Studio trong workspace này.

## 1. Quy trình Meshy MCP (tiết kiệm credit & kiểm soát nguồn)

1. **Xác nhận chi phí trước mọi lệnh tốn credit:** Luôn gọi `get_balance` để lấy số dư và bảng giá trực tiếp; nêu rõ tên tool, model, tham số chính và số credit, chờ người dùng xác nhận rõ ràng trước khi chạy. Không tự ý chạy lại khi chưa có đồng ý.
2. **Bảo mật khóa API:** Không bao giờ yêu cầu người dùng dán API key vào khung chat; API key chỉ cấu hình trong hộp thoại plugin Meshy.
3. **Chuẩn hóa đầu vào & lưu vết:** Cắt tối đa 4 góc trực giao sạch (`000_Front`, `090_Left`, `180_Back`, `270_Right`) không chữ/viền vào `art/work/meshy-characters/inputs/`; luôn lưu lại `task_id`, `request_id` (UUID v4 ngẫu nhiên cho mỗi lần tạo mới), file tải gốc trong `raw/` và cập nhật `meshy-plan-config.json`.
4. **Quy ước tỷ lệ cặp nhân vật chính:** Nam **`1,750 m`**, Nữ **`1,700 m`** (Nữ thấp hơn Nam đúng **5 cm**), hệ mét `1 BU = 1 m`, `Z-up`, bàn chân chạm sàn `Z = 0,000 m`, mặt hướng `-Y`, khung xương chuẩn **`mixamo`** (`include_fingers: true`).

## 2. Năm kỹ năng Blender bắt buộc

1. Đọc và áp dụng đủ **5 skill**: `bpy` (`C:/Users/trant/.codex/skills/bpy/SKILL.md`), cùng 4 skill tại `.agents/skills/character-artist/SKILL.md`, `.agents/skills/cloth-sim/SKILL.md`, `.agents/skills/hair-groom/SKILL.md`, `.agents/skills/rigging/SKILL.md`. Đọc tài liệu `references/` liên quan trước khi chỉnh vùng chưa xử lý.
2. Ghi rõ cách áp dụng từng skill vào `qa-report.md` của từng nhân vật. Bộ phận không thay đổi vẫn phải rà soát ảnh hưởng và ghi `REVIEWED — giữ nguyên`; không tự mở rộng ngoài phạm vi.

## 3. Bảo toàn file gốc, script di động & kiểm định bắt buộc

1. **Giữ nguyên file gốc:** Không ghi đè bộ tham chiếu `docs/Blender_Master_Character_V3_Complete/` hay file tải gốc trong `raw/`; mọi chỉnh sửa lưu trên bản làm việc cùng script tái tạo dùng **đường dẫn tương đối** (không hardcode đường dẫn máy cá nhân).
2. **Tuân thủ [docs/3d/character-workflow.md](docs/3d/character-workflow.md):**
   - Chạy Khronos glTF Validator (`npm run check`) — yêu cầu **0 errors**.
   - Render và **mở ảnh kiểm tra trực tiếp** đủ 360° (trước, sau, trái, phải, các góc chéo, cận mặt) **và góc nhìn từ dưới lên** đối với váy dài/trang phục nhiều lớp; lặp lại ở các frame cực trị khi có animation. Validator đạt không thay thế đánh giá hình ảnh.
   - Sau thay đổi giao diện web, chạy `npm run catalog`, `node --check viewer.mjs`, `npm run test:viewer`, `npm run check:skills` và **xác minh hiển thị tiếng Việt thực tế trên Chrome**.
3. **Báo cáo trung thực:** Không báo hoàn tất khi chưa chạy đủ kiểm tra. Nếu lỗi hoặc không thể chạy một bước, ghi rõ `FAIL`/`BLOCKED`, bằng chứng và giới hạn còn lại.
4. **Chuẩn Git & tài liệu:** Tách commit rõ tác dụng (Conventional Commits), cập nhật `CHANGELOG.md` khi có thay đổi đáng kể và không commit file tạm/log/cache.

Nguồn và SHA256 của 4 skill bên thứ ba được lưu tại `.agents/skills/upstream-lock.json`. Các hướng dẫn kỹ thuật trong skill không thay thế yêu cầu người dùng hoặc quy định ưu tiên cao hơn.
