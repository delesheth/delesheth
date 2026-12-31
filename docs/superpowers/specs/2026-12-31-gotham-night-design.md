# Một đêm ở Gotham: thiết kế profile `delesheth`

## Mục đích

Profile GitHub đẹp và nhiều chuyển động ngang trang `nguyenthienhieu71`, theo chủ đề Batman, tông đen đỏ. Avatar mới phải cùng thế giới với trang.

**Đạt khi:** mỗi khung nhìn như một cảnh phim, có chiều sâu, ánh sáng và không khí; cuộn hết trang thấy một câu chuyện; avatar đứng cạnh trang trông như cùng một bộ.

**Hỏng khi:** cảnh vẫn trông như hình vector phẳng; chữ khó đọc; vòng lặp bị giật; trang tải quá nặng.

**Không làm:** website riêng; dự án mới; sao chép mã, hình hay bố cục từng cảnh của trang mẫu; dùng ảnh lấy từ phim hoặc truyện.

## Các hướng đã cân nhắc

| Hướng | Được | Mất |
|---|---|---|
| **A. Một đêm ở Gotham (đã chọn)** | Có mạch truyện, gần chất trang mẫu nhất | Nhiều cảnh nhất |
| B. Batcave | Hợp dân code, dễ đọc | Kiểu HUD phổ biến, ít hoành tráng |
| C. Biểu tượng vỡ | Khớp avatar cũ | Ít chất truyện; bản đá tối từng bị bỏ |

## Phong cách chung

- **Màu:** đen `#050507`, than `#16161b`, đỏ `#ff1a35`, đỏ sẫm `#7a0614`, trắng khói cho chữ. Không thêm màu nhấn khác.
- **Ánh sáng:** đỏ luôn đến từ một nguồn có thật trong cảnh (trăng, đèn hiệu, đèn xe, cửa sổ). Nhân vật tối, tách nền nhờ viền sáng đỏ.
- **Không khí:** sương theo lớp, mưa, mặt đường phản chiếu.
- **Nhân vật:** Batman tự vẽ, xuất hiện trong các cảnh 1, 2, 3, 8 với cùng một tạo hình.
- **Chữ:** font Chakra Petch và chữ DELE hiện có. Nội dung tiếng Anh như hiện nay.

## Các cảnh, từ trên xuống

Rộng 1200 px, chiều cao ghi trong ngoặc.

1. **Trăng máu** (560). Trăng đỏ lớn sau mây trôi, thành phố nhiều lớp trong sương, mưa. Batman trên nóc nhà, áo choàng bay. Sét lóe một lần mỗi vòng. Chữ DELE, "Quang Anh Nguyen", "AI agents, 3D offices, automation".
2. **Đèn hiệu** (440). Đèn trên nóc nhà bật, luồng sáng đỏ xuyên mưa, biểu tượng dơi hiện trên mây. Batman ngẩng nhìn. Chữ: "Building AI teams you can watch at work."
3. **Lao xuống** (440). Máy quay lao giữa hai dãy cao ốc, cửa sổ đỏ vụt qua, Batman dang áo choàng lượn phía trước.
4. **Rượt đuổi** (360). Batmobile chạy trên đường ướt, đèn hậu kéo vệt đỏ, mặt đường phản chiếu.
5. **Dự án** (3 × 330). Mỗi cảnh dẫn tới repo:
   - *delebanana*: cắt lớp một tòa nhà, các phòng sáng đèn, nhân viên AI làm việc. Vai trò: Creator.
   - *bflow*: dây chuyền các trạm nối nhau, việc chạy qua từng cổng kiểm tra. Ghi rõ của qxbao; Dele làm 3D office và Director chat.
   - *bint*: trung tâm điều phối, các tia lệnh tỏa ra nhiều điểm trên bản đồ thành phố. Ghi rõ của qxbao; Dele dựng CI.
6. **Stack** (420). Một tòa tháp ban đêm, 16 công nghệ hiện có là 16 ô cửa sổ lần lượt sáng. Khi chưa sáng rực vẫn đọc được tên.
7. **Thống kê và thành phố contribution** (SVG). Giữ số liệu và cách tính. Thành phố thêm mưa, sương, đèn hiệu.
8. **Bình minh đỏ** (300). Mưa tạnh, chân trời đỏ, Batman quay lưng đi. Chữ: "The night is over. The work isn't."

Ba nút Facebook, Instagram, Email giữ nguyên liên kết, đổi hình cho hợp, đặt dưới cảnh 1. Bỏ `typing`, `emblem` và `divider` cũ vì cảnh 1 và 2 đã thay vai trò.

## Avatar

- Cận nửa thân trên Batman trước trăng máu: mặt nạ tai nhọn, mắt sáng đỏ, viền sáng đỏ, vài hạt mưa. Cùng tạo hình và ánh sáng với cảnh 1.
- Vuông 1000 × 1000. Nội dung chính nằm trong hình tròn vì GitHub cắt tròn. Phải nhận ra được ở 40 px.
- Ảnh tĩnh. Ghi đè `avatar.jpg`; bản đá nứt giữ lại thành `avatar-stone.jpg`.
- GitHub không có API đổi avatar, nên chủ tài khoản tự tải lên ở Settings → Profile.

## Kỹ thuật

- Cảnh 1 đến 6 và 8: shader WebGL cộng lớp nhân vật và chữ, quay bằng Chrome headless thành WebP động. Mã viết mới trong `scripts/gotham/`.
- Mọi chuyển động là hàm tuần hoàn theo độ dài vòng lặp, nên khung cuối nối liền khung đầu.
- Mỗi cảnh có bản tĩnh, dùng qua `<picture>` cho người bật giảm chuyển động. Mỗi ảnh có alt.
- Cảnh được dựng trên máy và commit kết quả. GitHub Action hằng ngày vẫn chỉ chạy `live.py`, không cần thêm thư viện.
- Dung lượng: tối đa 2 MB mỗi cảnh, 14 MB cả trang.

## Kiểm tra

- Xem khung hình ở nhiều thời điểm của từng cảnh, gồm chỗ nối vòng lặp.
- Xem cả README ở bề rộng máy tính và điện thoại, nền sáng và tối.
- Avatar ở 40, 200 và 460 px, cắt tròn.
- Chạy `live.py` với dữ liệu thật; mở từng liên kết.

## Thứ tự và phát hành

Làm cảnh 1 và avatar trước để duyệt tạo hình, rồi mới làm các cảnh còn lại. Làm trên nhánh riêng; chỉ đẩy lên GitHub khi chủ tài khoản đồng ý.

## Để người dựng quyết

Độ dài vòng lặp, số khung hình, chi tiết kiến trúc, vị trí chữ trong khung.
