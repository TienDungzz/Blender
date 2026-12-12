# QA Report — Nhân vật Nữ (`#meshy-female`, Meshy 7.5 + Hậu kỳ Blender 1,70 m)

- **Ngày thực hiện:** 2026-12-12
- **Nguồn ảnh tham chiếu (giữ nguyên gốc):** `docs/Blender_Master_Character_V3_Complete/Bảng tham chiếu váy cưới tím lộng lẫy-5.png` (4 góc trực giao cắt sạch bằng `art/work/meshy-characters/prepare_views.ps1`)
- **Meshy Task & Chi phí thực tế (30 credits):**
  - `multi_image_to_3d` (`meshy-7.5`, T-pose, PBR 2K, triangle 45.000 faces): `01a26887-f51c-714d-a223-2df63cd55583` (**30 credits**, `SUCCEEDED`, `riggable: true`)
- **Phiên bản Blender hậu kỳ & kiểm định:** Blender 4.5.15 LTS
- **Tài sản đầu ra:**
  - Bản raw tải gốc (giữ nguyên): `art/work/meshy-characters/female/raw/meshy-3cd55583.glb` (`11,58 MiB`)
  - Bản làm việc Blender: `art/work/meshy-characters/female/female-fixed.blend`
  - Bản xuất đã sửa lỗi: `art/work/meshy-characters/female/female-fixed.glb` (`14,92 MiB`, `42.436` tam giác)
- **Script tái tạo:** `art/work/meshy-characters/female/fix_female_underside.py`

## 1. Các lỗi đã xử lý trong Blender (0 Meshy credits)

1. **Đục mở mặt đáy tùng váy bị đóng kín:** Xóa chính xác `2.339` mặt phẳng đáy đóng đặc cùng mảnh thừa ở gấu váy (`z < 2,4 cm`), giữ nguyên 100% các nếp gấp voan lượn sóng bên ngoài và bật hiển thị 2 mặt cho lớp voan.
2. **Bổ sung lớp lót satin bên trong (`Female_Skirt_Lining`):** Dựng lớp lót tím nhạt lùi an toàn tối thiểu `2,2 cm` bên trong nếp váy bằng kiểm tra khoảng cách BVH (`BVHTree.FromBMesh`), đảm bảo không xuyên nếp ở mọi góc 360°.
3. **Bổ sung đôi chân giải phẫu (`Female_Legs`) & giày cao gót tím bạc đính đá Bảng 5 (`Female_Shoes`):** Chuẩn hóa tổng chiều cao đúng **`1,700 m`** (thấp hơn Nam `1,750 m` đúng **5 cm**), chân đặt gọn vào giày mũi nhọn gót mảnh chạm sàn `Z = 0,000 m`, màu da lấy mẫu trực tiếp từ cẳng tay/lòng bàn tay gốc.
4. **Làm sạch vết lem tím trên lòng bàn tay phải:** Chỉnh trực tiếp vùng UV lòng bàn tay phải (`18.829` pixel trên texture 2K) khớp tông da ấm tự nhiên, không ảnh hưởng các vùng khác.

## 2. Áp dụng đủ 5 kỹ năng bắt buộc (`AGENTS.md`)

1. **`bpy`** (`C:/Users/trant/.codex/skills/bpy/SKILL.md`) — **APPLIED**: viết script `fix_female_underside.py` dùng `bmesh`, `BVHTree`, đóng gói texture đã sửa, xuất GLB kèm MikkTSpace tangents và render 14 ảnh kiểm định (8 góc raw + 6 góc sau sửa).
2. **`character-artist`** (`.agents/skills/character-artist/SKILL.md`) — **APPLIED**: chuẩn hóa chiều cao `1,700 m`, dựng tỷ lệ chân nữ và mũi giày cao gót đúng Bảng 5, làm sạch sắc da lòng bàn tay phải và đối chiếu 360° khuôn mặt/corset/tay phồng.
3. **`cloth-sim`** (`.agents/skills/cloth-sim/SKILL.md`) — **APPLIED (drape & lining layering; chưa chạy physics sim)**: giữ phom nếp voan ngoài tự nhiên, tách riêng lớp lót `Female_Skirt_Lining` có khoảng hở BVH không xuyên vải, sẵn sàng cho bước weight paint/cloth-sim sau khi gắn rig.
4. **`hair-groom`** (`.agents/skills/hair-groom/SKILL.md`) — **REVIEWED — giữ nguyên**: kiểm tra búi tóc tết thấp và mái rẽ ngôi trên đủ 8 góc 360°; ghi nhận 2 lọn tóc mai mảnh và khuyên tai hơi dẹt khi zoom 100%.
5. **`rigging`** (`.agents/skills/rigging/SKILL.md`) — **REVIEWED — chưa rig (đang chờ xác nhận bước kế tiếp)**: bản `female-fixed.glb` hiện ở T-pose sạch, sàn `Z = 0,000 m`, cao `1,700 m`, `skins = 0`, `animations = 0`; tách sẵn 4 mesh (`Female_Gown_Main`, `Female_Skirt_Lining`, `Female_Legs`, `Female_Shoes`) thuận lợi cho việc gắn xương Mixamo và chỉnh weight tùng váy về sau.

## 3. Kết quả kiểm định

| Hạng mục | Trạng thái | Bằng chứng & Chi tiết |
| --- | --- | --- |
| Chiều cao & vị trí sàn | **PASS** | `1,700 m` (`Z = 0,000 .. 1,700 m`, thấp hơn Nam `1,750 m` đúng 5 cm; `review-fixed/fix-summary.json`). |
| Khronos glTF Validator (`female-fixed.glb`) | **PASS** | **0 errors, 0 warnings**, `42.436` tam giác (`female-fixed-validator.json`). |
| Render trực quan 360° & góc nhìn từ dưới lên | **PASS** | Đã mở kiểm tra trực tiếp `review-raw/female_360_sheet.png` và 6 ảnh sau sửa (`bottom_up.png`, `low_front.png`, `low_back.png`, `palm_closeup.png`, `front_full.png`, `back_full.png`): đáy váy rỗng gọn có lót satin + chân + giày cao gót, 0 dải lưới treo, 0 xuyên lót, lòng bàn tay sạch. |
| Character Studio & Tiếng Việt trên Chrome | **PASS** | `node --check viewer.mjs`, `npm run catalog`, `npm run test:viewer` (5/5 PASS), xác minh hiển thị thực tế `#meshy-female` trên Chrome. |
| Rig & Animation | **PENDING** | Chưa chạy `check_rigging` + `rig_model` (`mixamo`, `1,70 m`) — chờ người dùng xác nhận chi phí 6 credits ở bước tiếp theo. |
| Dung lượng web | **INFO** | `14,92 MiB` (texture PBR 2K PNG nhúng nguyên bản; phù hợp xem nội bộ Character Studio, sẽ tối ưu nén WebP/KTX2 khi đóng gói runtime `public/models/`). |
