# QA Report — Nhân vật Nam (`#meshy-male`, Meshy 7.5 + Mixamo Rig 1,75 m)

- **Ngày thực hiện:** 2026-12-12
- **Nguồn ảnh tham chiếu (giữ nguyên gốc):** `docs/Blender_Master_Character_V3_Complete/Bảng tham chiếu người mẫu nam toàn cảnh-2.png` (4 góc trực giao cắt sạch bằng `art/work/meshy-characters/prepare_views.ps1`)
- **Meshy Tasks & Chi phí thực tế (Tổng 36 credits; số dư còn 1.144 credits):**
  - `multi_image_to_3d` (`meshy-7.5`, T-pose, PBR 2K, triangle 35.000 faces): `01a26838-b327-7194-871c-a805b850aae1` (**30 credits**)
  - `check_rigging`: `01a2687b-341c-7163-8875-f7d286386384` (**1 credit**, `riggable: true`, `animation_type: "biped"`, 0 cảnh báo)
  - `rig_model` (`mixamo`, `height_meters: 1.75`, `include_fingers: true`): `01a2687b-d761-777c-9b6d-5dde55b1183c` (**5 credits**, gồm sẵn 2 clip `Walking` & `Running`)
- **Phiên bản Blender kiểm định:** Blender 4.5.15 LTS
- **Tài sản đầu ra:**
  - Bản raw chưa rig: `art/work/meshy-characters/male/raw/meshy-b850aae1.glb` (`11,09 MiB`)
  - Bản rigged Mixamo GLB: `art/work/meshy-characters/male/rigged/meshy-55b1183c.glb` (`11,54 MiB`)
  - Bản rigged Mixamo FBX (nhị phân nguyên khối kèm texture, sẵn mở rộng Mixamo/Blender/Unity/UE5): `art/work/meshy-characters/male/rigged/meshy-55b1183c.fbx` (`11,72 MiB`)
  - Clip Walking GLB: `art/work/meshy-characters/male/rigged/meshy-55b1183c-walking.glb` (`11,63 MiB`)
  - Clip Running GLB: `art/work/meshy-characters/male/rigged/meshy-55b1183c-running.glb` (`11,62 MiB`)
- **Script kiểm định & tái tạo:** `prepare_views.ps1`, `render_review_360.py`, `inspect_rigged.py`, `meshy-plan-config.json`

## 1. Áp dụng đủ 5 kỹ năng bắt buộc (`AGENTS.md`)

1. **`bpy`** (`C:/Users/trant/.codex/skills/bpy/SKILL.md`) — **APPLIED**: viết và chạy `render_review_360.py` + `inspect_rigged.py` trên Blender 4.5.15 LTS để đo biên tọa độ, kiểm tra số đỉnh/xương/trọng số và render 16 ảnh đối chiếu 360° + animation.
2. **`character-artist`** (`.agents/skills/character-artist/SKILL.md`) — **APPLIED**: kiểm tra tỷ lệ đầu–thân–chân, khuôn mặt bán tả thực, cổ áo hoa văn, logo tam giác, quần jeans ống suông và giày sneaker trên đủ 8 góc (`review-raw/male_360_sheet.png`).
3. **`rigging`** (`.agents/skills/rigging/SKILL.md`) — **APPLIED**: xác nhận khung xương chuẩn Mixamo `42` xương (gồm `16` xương ngón tay), tối đa `4` ảnh hưởng/đỉnh, `max_weight_sum_error = 0.0`, kiểm tra biến dạng vai/nách/khuỷu/hông/gối/ngón tay ở frame cực trị của `Walking` và `Running` (`review-rigged/male_anim_sheet.png`).
4. **`cloth-sim`** (`.agents/skills/cloth-sim/SKILL.md`) — **REVIEWED — giữ nguyên**: trang phục nam (áo sơ mi sơ vin + quần jeans ống suông) biến dạng theo skinning sạch, không rách/xuyên vải khi chạy bộ; không chạy physics sim ngoài phạm vi.
5. **`hair-groom`** (`.agents/skills/hair-groom/SKILL.md`) — **REVIEWED — giữ nguyên**: tóc bám chắc xương đầu ở cả 8 góc tĩnh và khi đi/chạy; ghi nhận vết nhỏ màu da ở mũi 1 lọn mái trán phải khi zoom 100%.

## 2. Kết quả kiểm định

| Hạng mục | Trạng thái | Bằng chứng & Chi tiết |
| --- | --- | --- |
| Chiều cao & tọa độ (`inspect_rigged.py`) | **PASS** | Đỉnh đầu `Z = 1.7500 m` đúng chuẩn yêu cầu (`review-rigged/rig-report.json`). |
| Khung xương & trọng số (`inspect_rigged.py`) | **PASS** | `42` xương Mixamo (`16` xương ngón tay), `max_influences = 4`, `max_weight_sum_error = 0.0`, `0` đỉnh nhân vật mất trọng số. |
| Khronos glTF Validator (3 file GLB) | **PASS (0 errors)** | `meshy-55b1183c.glb`, `-walking.glb`, `-running.glb` đều `0 errors`, `2 warnings` (cảnh báo tangent space & non-root skinned mesh chuẩn xuất Meshy/Mixamo; lưu tại `*-validator.json`). |
| Render trực quan 360° & Animation | **PASS** | Đã mở kiểm tra trực tiếp 8 góc tĩnh (`review-raw/male_360_sheet.png`) + 8 góc động `Walking`/`Running` (`review-rigged/male_anim_sheet.png`): không rách khớp, không xuyên lưới. |
| Character Studio & Tiếng Việt trên Chrome | **PASS** | Xác minh `viewer.mjs` (`node --check`, `test:viewer` 5/5 PASS), kiểm tra giao diện thực tế và tiếng Việt không lỗi mã hóa trên Chrome. |
| Giới hạn còn lại | **INFO** | File GLB rigged ~`11,6 MiB` (texture PBR 2K chưa nén WebP/KTX2, lớn hơn ngưỡng runtime web 5 MiB nếu deploy production; chạy mượt trong Character Studio nội bộ). Chưa có facial rig / viseme riêng (sẵn sàng mở rộng trong Blender về sau). |
