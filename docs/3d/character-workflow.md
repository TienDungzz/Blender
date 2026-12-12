# Nhân vật: trang phục, khuôn mặt, tóc và kiểm thử

## Skill bắt buộc

Mỗi tác vụ nhân vật phải đọc và sử dụng đủ năm skill theo `AGENTS.md`:

| Skill | Trách nhiệm |
| --- | --- |
| `bpy` (đã cài trong môi trường) | Thực thi Python Blender, dựng/sửa mesh, xuất và render bằng chứng. |
| [character-artist](../../.agents/skills/character-artist/SKILL.md) | Tỷ lệ, cấu trúc mặt, topology vùng biến dạng, quần áo tách mesh. |
| [cloth-sim](../../.agents/skills/cloth-sim/SKILL.md) | Độ vừa, độ dày, khoảng hở, va chạm, pin và bake khi cần mô phỏng. |
| [hair-groom](../../.agents/skills/hair-groom/SKILL.md) | Chân tóc, hướng tóc, hình dáng nhìn nhiều phía, hair cards/mesh phù hợp web. |
| [rigging](../../.agents/skills/rigging/SKILL.md) | Bind pose, trọng số, rig mặt và biến dạng khi chuyển động. |

Nếu một phần không thuộc phạm vi thay đổi, vẫn dùng skill đó để rà soát và ghi `REVIEWED — giữ nguyên`, kèm kết quả kiểm tra ảnh hưởng. Không tự mở rộng yêu cầu. Tóc curves và cloth cache phải được chuyển/bake sang biểu diễn được viewer hỗ trợ trước khi xuất GLB; không mặc định xuất nguyên mô phỏng Blender là hoạt động trên web.

Bốn skill tải từ [arjun988/blender-skills](https://github.com/arjun988/blender-skills), giấy phép MIT. Tài liệu riêng và thư mục `references` dùng chung được tải đầy đủ. Commit và SHA256 từng file ở [upstream-lock.json](../../.agents/skills/upstream-lock.json); giấy phép ở [UPSTREAM-LICENSE](../../.agents/skills/UPSTREAM-LICENSE). Đây là hướng dẫn quy trình, không phải addon tạo nhân vật tự động. Dùng Blender 4.5 của dự án và kiểm tra API thực tế trước khi áp dụng ví dụ bên ngoài.

## Các bước thực hiện

1. Ghi yêu cầu, nguồn asset, phong cách, phần cần thay đổi và animation cần giữ. Kiểm tra mesh, scale, normals, UV, material, rig/bind pose trước khi sửa.
2. Chỉnh trên bản làm việc. Trang phục phải có mép nối nhất quán và đủ khoảng hở khi gập; không chỉ tăng kích thước hoặc ẩn cơ thể để che lỗi. Chỉ ẩn phần cơ thể thực sự được vải che trong mọi tư thế cần dùng.
3. Khuôn mặt cần vòng lưới mắt–miệng phù hợp biểu cảm; tóc cần bám đầu khi xoay cổ và không có khe chân tóc ngoài thiết kế. Gắn trang phục/tóc vào đúng rig; chuẩn hóa trọng số và tối đa bốn ảnh hưởng mỗi đỉnh cho profile hiện tại.
4. Xuất GLB, kiểm thử chính file đã xuất và đã tối ưu. Nếu sửa sau test, chạy lại các bước bị ảnh hưởng.
5. Cập nhật poster, cache version, catalogue nếu cần; lưu báo cáo và giới hạn còn lại cùng asset.

## Các bước test bắt buộc

| Bước | Bằng chứng và điều kiện đạt |
| --- | --- |
| Hình học | Tọa độ hữu hạn; không mặt suy biến/trùng ngoài chủ ý; normals/UV đúng; không đỉnh không có trọng số trên phần skinned; tổng trọng số gần 1. Ghi rõ mép mở thiết kế như cổ áo, ống tay; không buộc mọi trang phục phải là khối kín. |
| Rig và animation | Kiểm tra đứng, bước chân đối nhau, nâng tay, squat và các clip đang dùng. Kiểm tra đầu/cuối vòng lặp theo thiết kế, không gán nhầm chân, không trượt tóc hoặc tách mép áo. |
| Mặt và tóc | Nếu có rig mặt: chớp mắt, há miệng, biểu cảm được yêu cầu; xoay/nghiêng cổ, nhìn gần chân tóc và sau đầu. Nếu không có, ghi rõ không có rig tương ứng. |
| Render trực quan | Render trước/sau/hai bên, ảnh gần vai–nách–eo–háng–gối và vùng vừa sửa, tại tư thế trung tính và tư thế cực trị. **Mở ảnh để xem**, so với bản gốc; không chấp nhận lỗ rách, xuyên vải rõ ràng hoặc da bị mất ngoài vùng che. Có thể dùng contact sheet để giảm số ảnh. |
| GLB | Chạy Khronos validator trên mọi file thay đổi: 0 error; xử lý hoặc giải thích warning theo asset. Import lại để kiểm tra skin/material/clip và biến dạng sau xuất. |
| Viewer | Kiểm tra tải thành công, loading biến mất, xoay/zoom, đổi phiên bản, đổi clip, phát/tạm dừng và console lỗi. HTTP 200 chỉ xác nhận file tồn tại, không thay thế kiểm tra viewer trực tiếp. |

Không dùng test số học thay cho kiểm tra xuyên vải bằng hình ảnh. Nếu không thể mở viewer trực tiếp, ghi `BLOCKED` cho bước viewer, không khẳng định đã xác minh hiển thị web.

## Lệnh kiểm định chuẩn của dự án

Chạy từ gốc workspace. Trong PowerShell dùng `npm.cmd`; thay `blender` bằng đường dẫn Blender thực tế nếu chưa có trong PATH.

```powershell
npm.cmd run check:skills
npm.cmd run catalog
npm.cmd run check
node --check viewer.mjs
npm.cmd run test:viewer
```

Mọi file GLB xuất mới hoặc chỉnh sửa trong `art/work/meshy-characters/` phải được chạy Khronos glTF Validator (`0 error`), mở ảnh render 360° kiểm tra trực tiếp và xác minh trên Chrome. `check:skills` chỉ kiểm tra gói skill và các liên kết nội bộ, không đánh giá chất lượng model.

## Báo cáo cho mỗi thay đổi

Lưu `qa-report.md` trong thư mục làm việc của asset, ghi:

- Yêu cầu, file nguồn, file đầu ra, phiên bản Blender và script tái tạo.
- Cách dùng đủ năm skill; phần nào được thay đổi, phần nào đã rà soát và giữ nguyên.
- Mỗi kiểm tra: lệnh/cách thực hiện, `PASS`/`FAIL`/`BLOCKED`, frame/clip đã xem, đường dẫn report và ảnh đã mở.
- Lỗi còn lại, cảnh báo và giới hạn; phân biệt test tự động với kiểm tra trực quan.

Chỉ xác nhận hoàn tất khi mọi bước cần thiết đều đạt. Có thể bàn giao bản thử với lỗi còn lại nhưng phải ghi rõ là bản thử chưa đạt, không mô tả là đã sửa hết.
