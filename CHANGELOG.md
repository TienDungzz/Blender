# Changelog

Tất cả các thay đổi đáng chú ý của dự án được ghi lại tại đây theo định dạng [Keep a Changelog](https://keepachangelog.com/vi/1.1.0/).

## [2.0.0] - 2026-12-12

### Added
- **Quy trình dựng nhân vật 3D bằng Meshy MCP + hậu kỳ Blender 4.5 (`art/work/meshy-characters/`):**
  - Script [prepare_views.ps1](art/work/meshy-characters/prepare_views.ps1) cắt tách 4 góc trực giao sạch (`000_Front`, `090_Left`, `180_Back`, `270_Right`) không đường viền/nhãn chữ cho cả Nam và Nữ từ bộ tham chiếu V3.
  - Cấu hình prompt & thông số Meshy ([meshy-plan-config.json](art/work/meshy-characters/meshy-plan-config.json)) và bộ script kiểm định Blender ([render_review_360.py](art/work/meshy-characters/render_review_360.py), [inspect_rigged.py](art/work/meshy-characters/inspect_rigged.py)).
  - **Nhân vật Nam (`#meshy-male`, 1,75 m):** sinh bằng `multi_image_to_3d` (`meshy-7.5`, PBR 2K, 35.000 tam giác), gắn rig Mixamo 42 xương (gồm 16 xương ngón tay) kèm 2 clip `Walking` & `Running` (GLB + FBX nhị phân nguyên khối) và [báo cáo QA](art/work/meshy-characters/male/qa-report.md).
  - **Nhân vật Nữ (`#meshy-female`, 1,70 m — thấp hơn Nam 5 cm):** sinh từ 4 góc Bảng 5 (`meshy-7.5`, PBR 2K, 45.000 tam giác), hậu kỳ trong Blender bằng [fix_female_underside.py](art/work/meshy-characters/female/fix_female_underside.py) và [báo cáo QA](art/work/meshy-characters/female/qa-report.md).
- **Kiểm định tự động & tiêu chuẩn repository:**
  - Script [validate-meshy-glbs.mjs](scripts/validate-meshy-glbs.mjs) chạy Khronos `gltf-validator` trên toàn bộ GLB Meshy.
  - Tài liệu chuẩn dự án: `CHANGELOG.md`, `.editorconfig`, `.gitattributes`, `.github/workflows/ci.yml`, `art/work/meshy-characters/README.md`.

### Fixed
- **Nhân vật Nữ (`female-fixed.glb`):** đục mở nắp đáy tùng váy bị đóng kín, bổ sung lớp lót satin bên trong (giữ khoảng hở BVH tối thiểu `2,2 cm` không xuyên nếp), thêm đôi chân giải phẫu + đôi giày cao gót tím bạc đính đá Bảng 5 chạm sàn `Z = 0,000 m`, và làm sạch vết lem tím trên lòng bàn tay phải (`0 errors, 0 warnings` trên Khronos Validator).
- **Tính di động của script:** thay thế toàn bộ đường dẫn tuyệt đối cá nhân trong `prepare_views.ps1` và `fix_female_underside.py` bằng đường dẫn tương đối theo vị trí script.

### Changed
- **Character Studio (`viewer.mjs`, `index.html`):** tái cấu trúc gọn theo danh sách `models` + `variants`, hỗ trợ trực tiếp `T-pose · Rig`, `Đi bộ`, `Chạy bộ`, phát/tạm dừng và xoay 360° cho 2 nhân vật Meshy (`2 / 2 model`).
- **Quy chuẩn dự án (`AGENTS.md`, `README.md`, `docs/3d/character-workflow.md`):** cập nhật đồng bộ quy trình Meshy MCP + 5 skill Blender bắt buộc và quy ước tỷ lệ Nam `1,75 m` / Nữ `1,70 m`.

### Removed
- Loại bỏ toàn bộ mã, tài sản thử nghiệm cũ, log tạm, tài liệu V2/Prompt Pack cũ và kho model chưa tối ưu/thiếu texture (~23 GB → `196 MiB`), chỉ giữ lại 2 nhân vật Meshy mới, bộ tham chiếu V3 gốc và bộ khung Character Studio gọn nhẹ.
