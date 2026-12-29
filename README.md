# peerreview-lab

Mô hình đồ chơi chính xác (exact toy models) quanh các con số headline
về giới hạn của peer review: điều các con số trong abstract tự nó hàm
ý, và điều chúng chưa nói.

**English summary:** Exact, standard-library-only toy models around the
headline numbers of arXiv:2612.42500 ("Limits of peer review: Persistent
misalignment with later scientific attention and methodological gaps"):
8,915 ICLR 2020–2022 submissions linked to 409,596 citations over three
years; 44.7–47.7% of the top-10%-cited papers fall outside the top 20%
by reviewer rating, 30.1–33.6% are still missed with unlimited
reviewers in a Spearman–Brown model, actual decisions miss 21.4% versus
26.2% for mean ratings at the same quota, and 60.8% of methodological
weaknesses later raised by citing papers were not raised in the original
reviews. This lab derives what those numbers alone imply — capture lift
over chance, precision at the stated quota, bounds on the
unlimited-reviewer gain, a toy diminishing-returns curve, quota
sensitivity of the decision comparison, and bounds on what a fourth
reviewer can add to weakness detection — labelling every extra
assumption as a toy scenario. No data linkage, rating model or weakness
matching from the paper is reproduced.

## Nguồn số liệu

Chỉ đọc abstract của arXiv:2612.42500, "Limits of peer review:
Persistent misalignment with later scientific attention and
methodological gaps" (Jiacheng Yao, Xiaoqian Zhang, Jinquan Zheng,
Chenyang Gu, Pujun Zheng, Meicong Zhang, Yufeng Duan, Guoxiu He,
Qi Zhang, Aixin Sun, nộp 26/12/2026). Abstract không nêu số reviewer
mỗi bài, tỉ lệ accept (quota) đứng sau con số 21,4%/26,2%, cách ghép
cặp các đầu khoảng 44,7–47,7% và 30,1–33,6% theo năm, tổng số điểm yếu
phương pháp, hay khoảng tin cậy — mọi chỗ cần các thứ đó đều là kịch
bản đồ chơi ghi rõ.

## Phát hiện chính

- **Quy mô**: 409.596/8.915 ≈ 45,94 trích dẫn/bài trong 3 năm. Nhóm
  top-10% trích dẫn là 891,5 bài (8.915 lẻ) nên số bài bị sót
  44,7–47,7% tương ứng ~398,5–425,2 bài — khoảng theo năm, không phải
  một đếm nguyên duy nhất.
- **Hơn ngẫu nhiên bao nhiêu**: chọn ngẫu nhiên 20% sót 80% nhóm
  top-trích-dẫn. Rating bắt được 52,3–55,3%, tức lift ×2,615–2,765 so
  ngẫu nhiên; precision trong top-20% rating là 26,15–27,65% so nền
  10%. Tốt hơn ngẫu nhiên gần gấp ba mà vẫn sót gần một nửa — hai câu
  này cùng đúng vì quota chỉ gấp đôi prevalence.
- **Vô hạn reviewer**: bắt tối đa 66,4–69,9%, vẫn sót khoảng một phần
  ba. Mức giảm sót không ghép cặp nằm trong [11,1; 17,6] điểm phần
  trăm; ghép cặp thấp-thấp/cao-cao cho giảm tương đối 32,7%/29,6%.
  Đường cong đồ chơi miss(k) = sàn + b/k neo tại k=3 (abstract nhắc
  reviewer thứ tư): k=4 sót 41,05%/44,18%, k=10 còn 34,48%/37,83%;
  cần k≥43–44 mới trong vòng 1 điểm phần trăm của sàn, k≥9 cho 5 điểm
  — lợi ích biên của reviewer thứ tư cho việc *chọn bài* chỉ ~3,5 điểm.
- **Quyết định thật vs điểm trung bình**: sót 21,4% vs 26,2% ở cùng
  quota — chênh 4,8 điểm, giảm tương đối đúng 24/131 ≈ 18,3%, odds
  ratio bắt bài 17161/13161 ≈ 1,304. Nhưng quota không được nêu: nếu
  quota accept là 32% thì precision chỉ 24,56% (vs 23,06% điểm trung
  bình), và con số sót 21,4% không so trực tiếp được với sót 44,7% ở
  quota 20% vì quota lớn hơn tự nó bắt nhiều hơn. Cỡ mẫu đồ chơi để
  phân biệt 21,4% với 26,2% ở power 80% là ~1.234/nhóm — lớn hơn cả
  nhóm top-trích-dẫn 892, nên chênh lệch này chỉ vững nhờ ghép cặp
  cùng tập bài, không phải hai mẫu độc lập.
- **Điểm yếu phương pháp**: review gốc nêu 39,2%, sót 60,8% — tỉ lệ
  sót/nêu đúng 76/49 ≈ 1,55. Reviewer thứ tư: chồng lấp hoàn toàn
  không thêm gì (39,2%), độc lập cho 48,49% (+9,3 điểm, mỗi reviewer
  tự thấy ~15,3%), rời nhau hoàn toàn cho 52,27% (+13,1 điểm). Abstract
  nói hầu hết điểm yếu khớp được chỉ một reviewer thấy, tức thực tế
  gần đầu rời nhau — ngược hẳn bài toán chọn bài, ở đó reviewer thêm
  gần như bão hoà. Cùng một reviewer thứ tư, hai bài toán, hai đáp án.
- **Nhiễu lấy mẫu đồ chơi**: Wilson n=892 cho sót rating
  [41,47%; 47,98%] và [44,44%; 50,98%] chồng nhau nhiều — khoảng
  44,7–47,7% theo năm nằm trong nhiễu của một năm đơn lẻ.

## Chạy

```bash
python3 -m benchmarks.bench
python3 -m unittest discover -s tests -v
```

Thư viện chuẩn thuần, số học chính xác bằng `fractions.Fraction`.

## Giới hạn

Chỉ abstract; không tái lập liên kết dữ liệu ICLR/trích dẫn, mô hình
Spearman–Brown, hay khớp điểm yếu của bài gốc. Đường cong miss(k), quota
accept, mô hình hợp nhất điểm yếu và Wilson đều là đồ chơi ghi rõ giả
định. v0.2 dự kiến đọc toàn văn: số reviewer mỗi bài, quota từng năm,
ghép cặp khoảng theo năm, tổng số điểm yếu và phân phối số reviewer
thấy mỗi điểm yếu.
