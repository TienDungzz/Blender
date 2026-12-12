# Meshy Characters — Quy trình & Tài sản 3D

Thư mục này chứa toàn bộ đầu vào 4 góc sạch, cấu hình Meshy, file tải gốc (`raw/`), bản hậu kỳ Blender 4.5, ảnh kiểm định 360° và báo cáo QA của cặp nhân vật **Nam (`1,75 m`)** và **Nữ (`1,70 m`)** (Nữ thấp hơn Nam đúng **5 cm**).

## Bảng theo dõi Meshy Tasks & Credits

| Nhân vật | Giai đoạn | Tool / Model | Task ID | Chi phí | Trạng thái |
| --- | --- | --- | --- | ---: | --- |
| **Nam (`1,75 m`)** | Sinh 3D + PBR 2K | `multi_image_to_3d` (`meshy-7.5`, T-pose, 35k tris) | `01a26838-b327-7194-871c-a805b850aae1` | 30 cr | `SUCCEEDED` |
| **Nam (`1,75 m`)** | Kiểm tra rig | `check_rigging` | `01a2687b-341c-7163-8875-f7d286386384` | 1 cr | `PASS (biped)` |
| **Nam (`1,75 m`)** | Gắn rig & animation | `rig_model` (`mixamo`, `1.75 m`, fingers, Walk+Run) | `01a2687b-d761-777c-9b6d-5dde55b1183c` | 5 cr | `SUCCEEDED` |
| **Nữ (`1,70 m`)** | Sinh 3D + PBR 2K | `multi_image_to_3d` (`meshy-7.5`, T-pose, 45k tris) | `01a26887-f51c-714d-a223-2df63cd55583` | 30 cr | `SUCCEEDED` |
| **Nữ (`1,70 m`)** | Hậu kỳ lòng váy, chân, giày & tay | Blender 4.5 (`female/fix_female_underside.py`) | *(local)* | 0 cr | `PASS (0 err, 0 warn)` |
| **Nữ (`1,70 m`)** | Gắn rig Mixamo `1,70 m` | `check_rigging` + `rig_model` | *(chưa chạy)* | *(dự kiến 6 cr)* | `PENDING USER OK` |

## Script tái tạo & kiểm định

Chạy từ gốc workspace (mọi đường dẫn đều tương đối, không phụ thuộc máy cá nhân):

```powershell
# 1. Cắt lại 4 góc trực giao sạch từ bộ tham chiếu V3
powershell -NoProfile -ExecutionPolicy Bypass -File art/work/meshy-characters/prepare_views.ps1

# 2. Hậu kỳ bản Nữ trong Blender 4.5 (mở đáy váy, thêm lót satin, chân, giày cao gót Bảng 5, sạch lòng bàn tay)
blender -b --python-exit-code 1 --python art/work/meshy-characters/female/fix_female_underside.py

# 3. Render kiểm định 360° cho bất kỳ GLB nào
blender -b --python-exit-code 1 --python art/work/meshy-characters/render_review_360.py -- <input.glb> <out_dir>

# 4. Kiểm tra rig Mixamo & render 8 góc animation Walking/Running
blender -b --python-exit-code 1 --python art/work/meshy-characters/inspect_rigged.py -- <rigged.glb> <walk.glb> <run.glb> <out_dir>
```

Xem báo cáo kiểm định chi tiết từng nhân vật tại [male/qa-report.md](male/qa-report.md) và [female/qa-report.md](female/qa-report.md).
