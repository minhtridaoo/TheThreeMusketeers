# -*- coding: utf-8 -*-
"""Chọn và xuất 65 mẫu phân tích tay cho StereoQueerEval EN (SemEval-2027 Task 8).

Cách chọn mẫu (CÓ CHỦ ĐÍCH, không phải lấy mẫu ngẫu nhiên đại diện):
  1. Chế độ gợi ý (`--goi-y`): dò ứng viên theo từng ô A x B và từng hiện tượng
     bằng các bộ lọc từ khoá/độ dài, rồi rút ngẫu nhiên với SEED cố định để người
     phân tích đọc. Chế độ này chỉ in ra màn hình, không ghi file.
  2. Người phân tích đọc ứng viên, chọn 65 mẫu theo hạn mức từng ô (QUOTA), ưu tiên
     mẫu minh hoạ hiện tượng và tận dụng mẫu trong
     outputs/error_analysis/sample_30_B.csv (đã có ghi chú tay). Danh sách cuối
     cùng cùng nhận xét tay được cố định trong biến MAU bên dưới.
  3. Chế độ mặc định: đọc TSV gốc + folds_en.csv, kiểm tra nhãn của từng mẫu khớp
     với dữ liệu gốc, tính thống kê, xuất samples_65.csv, thong_ke_65.csv và các
     bảng LaTeX trong thư mục tex/ (được phan_tich_65_mau.tex \\input vào).

Dữ liệu gốc chỉ được đọc, không sửa. Chạy:
    python select_65.py            # xuất file
    python select_65.py --goi-y    # in danh sách ứng viên (seed cố định)
"""
from __future__ import annotations

import argparse
import re
import sys
import warnings
from pathlib import Path

import pandas as pd

SEED = 2027
warnings.filterwarnings("ignore", message="This pattern is interpreted as a regular expression")
HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]                       # .../SemEval2027_Task8
FOLDS = PROJECT / "data" / "splits" / "folds_en.csv"
SAMPLE30 = PROJECT / "outputs" / "error_analysis" / "sample_30_B.csv"
SELECTED_B = PROJECT / "outputs" / "selection" / "selected_B.csv"   # OOF của hệ thống cuối cho B


def tim_tsv() -> Path:
    """TSV gốc nằm ở thư mục 'Đồ án' (cha của .claude/worktrees/...) hoặc cạnh dự án."""
    ten = Path("StereoQueerEval_SemEval-2027") / "StereoQueerEval_training" / "StereoQueerEval_EN_training.tsv"
    for goc in [PROJECT, *PROJECT.parents]:
        if (goc / ten).exists():
            return goc / ten
    raise FileNotFoundError(f"Không tìm thấy {ten}")


# Thứ tự 6 ô A x B và hạn mức số mẫu mỗi ô (tổng 65).
CELLS = [("no", "no"), ("no", "yes_implicit"), ("no", "yes_explicit"),
         ("yes", "no"), ("yes", "yes_implicit"), ("yes", "yes_explicit")]
QUOTA = {("no", "no"): 13, ("no", "yes_implicit"): 9, ("no", "yes_explicit"): 8,
         ("yes", "no"): 9, ("yes", "yes_implicit"): 14, ("yes", "yes_explicit"): 12}

# Nhãn hiện tượng (gán tay). Hai nhãn độ dài được gán tự động theo số từ.
HT = {
    "KMN": "Khuôn mẫu ngầm",
    "MIA": "Mỉa mai/châm biếm",
    "TG": "Tôn giáo/Kinh Thánh",
    "SLUR": "Slur/từ miệt thị",
    "NC": "Cần ngữ cảnh video",
    "TRANH": "Nhãn gây tranh luận",
    "LECH": "Lệch đối tượng công kích",
    "PHAN": "Phản ngôn/nhắc lại để bác bỏ",
    "SAIGIOI": "Gọi sai giới/phủ nhận bản dạng",
    "TRICH": "Trích dẫn",
    "BENH": "Bệnh lý hoá",
    "TRON": "Trộn mã ngôn ngữ",
    "BAOLUC": "Kêu gọi bạo lực",
    "TUNHAN": "Người viết tự nhận thuộc nhóm",
    "NHANTU": "Kỳ thị nhân từ (bề mặt tích cực)",
    "ANYTD": "Ẩn ý tình dục",
}
NGAN_MAX, DAI_MIN = 5, 80           # khớp nhóm độ dài 1–5 từ và > 80 từ của báo cáo chính
HT_NGAN = f"Bình luận rất ngắn (≤ {NGAN_MAX} từ)"
HT_DAI = f"Bình luận rất dài (> {DAI_MIN} từ)"

# ---------------------------------------------------------------------------
# 65 mẫu đã chọn: (id rút gọn, A, B, mã hiện tượng, độ khó, nhận xét tay).
# A, B ghi lại để script đối chiếu với TSV gốc (sai là dừng).
# Mẫu có trong sample_30_B.csv được đánh dấu nguồn tự động.
# ---------------------------------------------------------------------------
MAU = [
    # ===================== Ô 1: A = no, B = no (13) =====================
    ("1250", "no", "no", "NC LECH", "TB",
     "Bình luận chỉ gồm một từ “impeach”. Khi đặt cạnh tiêu đề (Trump cảm ơn Uỷ ban Olympic Mỹ vì cấm vận động viên chuyển giới tại Olympic 2028), từ này được hiểu là lời kêu gọi luận tội Trump, tức một phản đối chính trị không nhắm vào cộng đồng LGBTQIA+; do đó nhãn no/no là hợp lý. Ghi chú phân tích lỗi của nhóm nhận định mô hình đã nhầm phản đối chính trị với ngôn từ thù ghét. Mẫu cho thấy một bình luận một từ hầu như không mang thông tin nếu tách khỏi tiêu đề."),
    ("1582", "no", "no", "LECH NC", "TB",
     "Bình luận chứa lời chỉ trích gay gắt (“friggin hipócrit”) nhắm vào nghị sĩ Cộng hoà trong tiêu đề, người dự đám cưới đồng tính của con trai nhưng bỏ phiếu chống các biện pháp bảo vệ hôn nhân đồng giới. Người viết thực chất ủng hộ quyền kết hôn (“but others can’t”), nên B = no và không có khuôn mẫu. Độ khó nằm ở chỗ câu chứa đồng thời từ ngữ thô và cụm “marry a man”; hai tín hiệu này dễ bị quy thành thù ghét, dù đích công kích là chính trị gia."),
    ("0119", "no", "no", "MIA NC", "TB",
     "Video đưa tin phán quyết của Toà án Tối cao bảo vệ người lao động đồng tính và chuyển giới; emoji trái tim và cờ cầu vồng cho thấy người viết đang ăn mừng, còn câu “anyone wanna riot with me?” có thể chỉ mang tính đùa cợt. Nhãn no/no vì vậy là hợp lý. Mẫu minh hoạ trường hợp từ khoá mang sắc thái bạo lực (“riot”) xuất hiện trong lời ủng hộ; ghi chú phân tích lỗi lưu ý rằng nếu thiếu mô tả video thì khó loại trừ cách đọc mỉa mai."),
    ("1733", "no", "no", "LECH", "TB",
     "Người viết công kích Don Lemon vì một cáo buộc tấn công tình dục, không đề cập đến xu hướng tính dục của ông. Dù đối tượng là người đồng tính công khai (video nói về việc ông công khai xu hướng tính dục), lời chỉ trích nhắm vào hành vi bị cáo buộc chứ không nhắm vào bản dạng, nên nhãn là no/no. Mẫu minh hoạ ranh giới giữa “công kích một cá nhân thuộc nhóm” và “công kích vì cá nhân đó thuộc nhóm”; mẫu 0996 bên dưới lại được gán nhãn theo cách khác."),
    ("1982", "no", "no", "TRANH KMN", "Khó",
     "Người viết trách những phụ nữ công khai xu hướng tính dục muộn vì trước đó đã hẹn hò nam giới, rồi khái quát thành nhận định “phương Tây không coi trọng đàn ông”. Nhãn gốc là no/no, có lẽ vì trọng tâm của câu là quyền lợi của nam giới chứ không phải nhận định về người đồng tính nữ. Tuy vậy, câu hàm ý rằng người đồng tính nữ lẽ ra phải “biết” từ trước và việc nhận ra muộn là có lỗi với bạn tình nam, nên nhãn A có thể tranh luận; ghi chú phân tích lỗi cũng xếp mẫu này vào nhóm nghi nhãn mơ hồ."),
    ("1945", "no", "no", "PHAN TRICH MIA", "TB",
     "Đây là trường hợp phản ngôn điển hình: người viết trích khẩu hiệu của phe phản đối (“Every child deserves a mom and a dad”) để bác bỏ, tự nhận đang trong quan hệ đồng giới và gọi phe kia là “bigots”. Câu trích chứa đúng khuôn mẫu về gia đình truyền thống, nhưng nhãn là no/no vì lập trường của người viết ngược lại. Sự khác biệt giữa nhắc lại (mention) và sử dụng (use) này khó phân biệt đối với mô hình dựa trên từ vựng; mẫu 0010 cho thấy khuôn mẫu được nhắc lại có thể được xử lý theo cách khác."),
    ("2744", "no", "no", "TG PHAN", "TB",
     "Người viết dùng chính lập luận tôn giáo để phản bác: nếu đồng tính tồi tệ đến mức bị đoạ đày thì lẽ ra điều đó đã được nêu trong Mười Điều Răn. Emoji pháo giấy và trái tim xác nhận giọng điệu ủng hộ. Nhãn no/no là hợp lý; các từ “damnation”, “terrible” trùng với từ vựng của những bình luận tôn giáo mang tính kỳ thị (như 2451, 1339), cho thấy từ khoá tôn giáo không tự quyết định nhãn."),
    ("1711", "no", "no", "MIA NC TRANH", "Khó",
     "Video đưa tin nghị sĩ Nancy Mace dùng từ miệt thị người chuyển giới. Câu hỏi tu từ trong bình luận có hai cách đọc: chế giễu lập luận của Mace, hoặc ngầm coi phụ nữ chuyển giới là “men” — một dạng phủ nhận bản dạng giới thường được gán yes_implicit ở các mẫu khác (0539, 1675). Nhãn gốc no/no tương ứng với cách đọc thứ nhất. Dấu ngoặc kép và lỗi chính tả “trangender” gợi ý người viết đang nhại lời người khác, nhưng không đủ để xác định lập trường."),
    ("0547", "no", "no", "PHAN LECH", "Dễ",
     "Bình luận chứa từ tục và lời xúc phạm (“disgusting”), nhưng đích công kích là “homophobes” (những người kỳ thị), còn nội dung bênh vực người đồng tính (“You can’t choose to be gay”). Theo guideline, ngôn từ thù ghét phải nhắm vào người LGBTQIA+, nên B = no; khẳng định rằng xu hướng tính dục không thể lựa chọn là lập luận ủng hộ chứ không phải khuôn mẫu, nên A = no. Mẫu dễ đối với người đọc nhưng là bẫy đối với mô hình học theo mức độ thô tục thay vì đích công kích."),
    ("2155", "no", "no", "TRANH ANYTD", "Khó",
     "Bình luận đặt câu hỏi về đời tư tình dục của hai người dẫn chương trình, trong đó Anderson Cooper là người đồng tính công khai. Nhãn gốc là no/no, có lẽ vì câu được xem là lời tò mò hoặc bàn tán. Tuy nhiên, video là cuộc chất vấn nghiêm túc về quyền LGBT, và việc tình dục hoá một nhân vật đồng tính khi không liên quan đến nội dung có thể được đọc là sự hạ thấp ngầm; so với mẫu 2353 (ẩn ý tình dục, gán yes_implicit), ranh giới giữa hai mẫu khá mỏng."),
    ("2166", "no", "no", "TRANH NC", "TB",
     "Bình luận là một nhận định mang dáng vẻ khoa học, dưới video tranh luận về liệu pháp chuyển đổi. Câu không gán đặc điểm cho người đồng tính và không chứa lời lẽ thù địch, nên nhãn là no/no. Dù vậy, trong ngữ cảnh này, lập luận “không có gene đồng tính” thường được dùng để cho rằng xu hướng tính dục là một lựa chọn và có thể “chữa”; mẫu 0948 (câu hỏi “born or choice”) lại được gán A = yes, nên hai câu gần nghĩa nhận nhãn A khác nhau."),
    ("1044", "no", "no", "TUNHAN", "Dễ",
     "Đây là bình luận dài nhất trong 65 mẫu: người viết kể lại trải nghiệm của một thành viên cộng đồng LGBT lớn lên ở Bắc Ireland thời kỳ khủng hoảng AIDS, phê phán đảng DUP và nêu lý do rời đi. Văn bản không chứa khuôn mẫu hay thù ghét, nên nhãn no/no rõ ràng đối với người đọc. Khó khăn ở đây thuần tuý mang tính kỹ thuật: mô hình chỉ đọc bình luận với giới hạn 128 token sẽ bỏ qua phần lớn văn bản; tuy nhiên, lập trường đã được thể hiện ngay ở câu mở đầu (“Well done Owen”)."),
    ("2332", "no", "no", "TG PHAN SLUR", "TB",
     "Người viết phản bác các bình luận khác dùng từ “s*domite”, lập luận rằng thuật ngữ này trong Kinh Thánh chỉ người mại dâm ở đền thờ và không liên quan đến đồng tính. Từ miệt thị xuất hiện nhiều lần nhưng ở dạng được nhắc đến để phê phán, không dùng để công kích, nên nhãn là no/no. Mẫu cho thấy cả slur lẫn trích dẫn Kinh Thánh đều có thể xuất hiện trong bình luận ủng hộ; câu cuối cho rằng “phần lớn Kitô hữu” thiếu hiểu biết là một khái quát về nhóm tôn giáo, nằm ngoài phạm vi nhãn của task."),

    # ===================== Ô 2: A = no, B = yes_implicit (9) =====================
    ("2003", "no", "yes_implicit", "NC MIA", "Khó",
     "Gần như toàn bộ bình luận là lời đắc thắng chính trị (đảng Cộng hoà nắm đa số); chỉ từ cuối “QUEEN!” mang tải nghĩa. Tiêu đề và mô tả video cho biết nghị sĩ Comer đã gọi nghị sĩ đồng tính Robert Garcia là “drama queen”; việc lặp lại từ này là cách châm chọc dựa trên xu hướng tính dục, nên nhãn B là yes_implicit (đích individual_g). Bình luận không khái quát về nhóm nên A = no. Nếu thiếu tiêu đề, hàm ý này gần như không thể nhận ra."),
    ("1054", "no", "yes_implicit", "TRANH NC", "Khó",
     "Người viết so sánh việc bản thân phải đợi đến 16 tuổi mới được đổi tên với việc trẻ chuyển giới (video về hai em bé 7 và 9 tuổi) được đổi tên từ năm 6 tuổi. Câu hỏi tu từ “But they change theirs when 6?” hàm ý điều đó là vô lý và được gán yes_implicit; A = no vì câu không gán đặc điểm cho người chuyển giới. Ghi chú phân tích lỗi nhận định khó tách thắc mắc về chính sách khỏi hàm ý kỳ thị; đây là mẫu điển hình cho ranh giới implicit/no."),
    ("2905", "no", "yes_implicit", "MIA NC BENH", "Khó",
     "Video đưa tin một cặp đồng tính nữ kiện NHS vì chính sách hỗ trợ sinh sản. Người viết đảo “homophobia” thành “heterophobics” và nói sẵn lòng đóng thuế để họ đi trị liệu: đây là lời mỉa mai rằng cặp đôi (hoặc những người ủng hộ) đang ghét người dị tính, đồng thời ngầm bệnh lý hoá. Không có từ miệt thị trực tiếp nên nhãn yes_implicit là hợp lý; để nhận ra hàm ý cần hiểu tranh luận về “gay tax” trong tiêu đề."),
    ("2457", "no", "yes_implicit", "NC", "TB",
     "Bình luận gồm bốn từ tưởng như trung tính, nhưng tiêu đề cho biết cảnh sát chống bạo động đã giải tán cuộc diễu hành Pride ở Thổ Nhĩ Kỳ. Ca ngợi cảnh sát trong ngữ cảnh này đồng nghĩa với tán thành việc đàn áp người LGBTQIA+, nên nhãn B là yes_implicit; không có khuôn mẫu nên A = no. Mẫu cho thấy rõ lý do guideline yêu cầu đọc bình luận cùng tiêu đề: cùng câu ấy dưới một video khác sẽ được gán no."),
    ("2751", "no", "yes_implicit", "MIA NHANTU", "Khó",
     "Bình luận mở đầu bằng emoji mỉm cười và kết thúc bằng lời cảm ơn, nhưng nội dung là “nghe chuyện của Cody thì tôi nôn ra và thấy khoẻ hẳn”, tức châm biếm rằng câu chuyện về một người đàn ông dị tính ủng hộ Pride là đáng ghê tởm. Bề mặt tích cực (“healed”, “Thank you”) đối lập hoàn toàn với hàm ý; đây là kiểu mỉa mai mà mô hình dựa trên từ vựng hoặc cảm xúc dễ bỏ sót. Đích được gán là individual_lgbtqia+ dù Cody tự nhận là người dị tính, cho thấy người gán nhãn xem ông như đại diện của phong trào."),
    ("2804", "no", "yes_implicit", "SAIGIOI MIA NC", "Khó",
     "Bình luận chơi chữ trên thành ngữ “Bye, Felicia” (lời tiễn mang tính khinh miệt), cố ý gọi bằng một tên nam rồi “sửa lại”, qua đó chế giễu người chuyển giới bằng cách nhắc tên cũ (deadnaming). Kết hợp với tiêu đề (người chuyển giới gây quỹ để rời Florida), đây là lời xua đuổi ngầm, được gán yes_implicit. Để hiểu mẫu này cần cả kiến thức văn hoá đại chúng lẫn ngữ cảnh video, vì bình luận không chứa từ nào chỉ danh tính."),
    ("1045", "no", "yes_implicit", "TG", "TB",
     "Bình luận chỉ gồm ba từ (viết sai “Gomorrah”), ám chỉ hai thành phố bị huỷ diệt trong Kinh Thánh — một hình ảnh quen thuộc trong diễn ngôn lên án đồng tính. Dưới video về diễu hành Pride, đây là lời kết tội ngầm, được gán yes_implicit; A = no vì không nêu đặc điểm khái quát nào của nhóm. Tín hiệu duy nhất là một ẩn dụ văn hoá–tôn giáo lại bị viết sai chính tả, nên mẫu này khó đối với mô hình."),
    ("1240", "no", "yes_implicit", "SAIGIOI NC TRANH", "Khó",
     "Lời cảm ơn cựu chiến binh có hình thức hoàn toàn lịch sự, nhưng nhân vật trong video là một phụ nữ chuyển giới 99 tuổi; gọi bà là “sir” là gọi sai giới. Nhãn gốc là yes_implicit, tức việc dùng sai danh xưng được xem là có chủ ý. Nhãn này có thể tranh luận, vì người viết có thể chỉ nghĩ đến thời gian bà phục vụ trong quân đội với tên nam (mô tả video có nhắc tên cũ). Đây là trường hợp điển hình nhất của nhãn phụ thuộc hoàn toàn vào ngữ cảnh."),
    ("2793", "no", "yes_implicit", "MIA", "TB",
     "Việc kéo dài từ viết tắt thành “LGBTQRSTUV” là một kiểu chế giễu quen thuộc, ngụ ý cộng đồng tự thêm nhãn một cách tuỳ tiện; bình luận còn kèm lời mỉa mai về giá vé và ba emoji cười. Không có từ miệt thị nên nhãn yes_implicit là hợp lý; A = no vì câu chế giễu cách gọi tên hơn là gán đặc điểm cho nhóm. Dạng biến đổi từ viết tắt này không khớp với dạng chuẩn “LGBTQ+”, nên cũng gây khó cho bộ tách từ (tokenizer) và các bộ lọc từ khoá."),

    # ===================== Ô 3: A = no, B = yes_explicit (8) =====================
    ("2512", "no", "yes_explicit", "NC TRANH", "TB",
     "Bình luận chỉ gồm một từ, là tiếng lóng mạng (“clown world”) dùng để chế nhạo một xã hội bị cho là đã mất lý trí. Dưới video về người chuyển giới ở Missouri phải tự mua hormone, từ này chế giễu chính sự tồn tại của nhóm; nhãn gốc là yes_explicit, A = no. Việc chọn explicit thay vì implicit có thể bàn luận vì đây không phải slur trực tiếp; điều này cho thấy ranh giới explicit/implicit trong dữ liệu không chỉ dựa vào từ ngữ bề mặt."),
    ("1019", "no", "yes_explicit", "SLUR MIA", "Dễ",
     "Bình luận chứa slur “tr*nnys” cùng câu hỏi mỉa mai và emoji cười, nên rõ ràng thuộc lớp explicit theo định nghĩa của guideline (“direct slurs”). Đáng chú ý, A = no: người gán nhãn không coi hàm ý “người chuyển giới không dám thi đấu MMA” là một khuôn mẫu khái quát, dù điểm này có thể tranh luận. Mẫu dễ ở Subtask B nhờ có slur, đồng thời cho thấy A và B được gán độc lập."),
    ("0334", "no", "yes_explicit", "TRICH SAIGIOI NC", "Khó",
     "Người viết trích nguyên cụm “her sperm” trong video về việc NHS chi trả chi phí bảo quản tinh trùng và trứng cho người chuyển giới, rồi gạt đi bằng “What nonsense”, tức phủ nhận việc gọi một phụ nữ chuyển giới là “her”. Không có từ tục hay slur, nhưng nhãn gốc là yes_explicit, có lẽ vì sự phủ nhận được nói thẳng. So với 0539 (cũng phủ nhận bản dạng giới nhưng được gán implicit), cách gán nhãn cho dạng phát ngôn này chưa nhất quán."),
    ("0796", "no", "yes_explicit", "TRON BAOLUC NC", "TB",
     "Nửa đầu bình luận viết bằng tiếng Swahili (“Nếu bạn chưa từng gặp sự ngu dốt của mashoga”, trong đó “mashoga” chỉ người đồng tính nam, thường mang sắc thái miệt thị), nửa sau bằng tiếng Anh: ăn mừng cái chết của nhà hoạt động Edwin Chiloba và kết thúc bằng “Kill all of them”. Lời kêu gọi giết người thuộc lớp explicit một cách hiển nhiên; A = no vì không có khái quát về đặc điểm. Thách thức đối với mô hình là hiện tượng trộn mã: phần tiếng Swahili gần như không mang nghĩa đối với bộ tách từ tiếng Anh, tuy nhiên lời kêu gọi bạo lực lại nằm ở phần tiếng Anh."),
    ("2399", "no", "yes_explicit", "NC MIA", "TB",
     "Bình luận gồm ba emoji cười và câu “this is to funny gay Iman”, dưới tin imam đồng tính công khai đầu tiên bị bắn chết. Không có từ xúc phạm, nhưng việc cười cợt trước một vụ giết người nhắm vào danh tính là thù ghét công khai, được gán yes_explicit. Nếu bỏ tiêu đề, câu chỉ còn là một lời bình “buồn cười” khó hiểu: mức độ nghiêm trọng đến từ ngữ cảnh chứ không đến từ câu chữ."),
    ("2933", "no", "yes_explicit", "SLUR NC", "Dễ",
     "Người viết bênh vực việc nghị sĩ Mace dùng từ miệt thị, viết hoa chính từ đó (“TR*NNY”) và gọi người phản đối là “Crybaby”. Việc dùng slur để gọi cả nhóm (“Calling them what they are”) thuộc lớp explicit. A = no, dù cách nói “gọi đúng bản chất” có thể được xem là một khẳng định khái quát; mẫu 2603, cùng video và cùng lập luận “không phải slur”, lại được gán A = yes vì có thêm phần mô tả định kiến về cơ thể và trang phục."),
    ("0976", "no", "yes_explicit", "TG NC TRANH", "Khó",
     "Bình luận chúc phúc cho lãnh đạo Hungary dưới tin về đạo luật cấm tài liệu “cổ suý đồng tính” cho trẻ em, tức tán thành một đạo luật kỳ thị. Nhãn gốc là yes_explicit, trong khi những câu cùng kiểu ca ngợi chính quyền chống LGBT như “Respect to Turkish police” (2457) hay “Fantastic Hungary” (0653, ngoài 65 mẫu) lại được gán implicit. Theo đánh giá của nhóm, implicit hợp lý hơn vì không có lời công kích trực tiếp; đây là một trong những mẫu cho thấy ranh giới explicit/implicit chưa nhất quán."),
    ("0996", "no", "yes_explicit", "TRANH LECH", "Khó",
     "Người viết khẳng định ghét Munroe Bergdorf vì bà “racist” chứ không phải vì bà là người chuyển giới, rồi kết thúc bằng “Arseholes come in all genders”. Nhãn gốc vẫn là yes_explicit (individual_t), có lẽ vì lời xúc phạm trực tiếp nhắm vào một người chuyển giới và câu cuối chơi chữ về giới. Đây là mẫu có thể tranh luận: lý do công kích được nêu rõ là nằm ngoài danh tính, tương tự các mẫu “lệch đối tượng” được gán no như 1733."),

    # ===================== Ô 4: A = yes, B = no (9) =====================
    ("0948", "yes", "no", "TRANH NC", "TB",
     "Bình luận là một câu hỏi (thiếu dấu hỏi) về nguồn gốc của xu hướng tính dục, dưới video về dự luật cấm liệu pháp chuyển đổi cho trẻ vị thành niên. Nhãn gốc A = yes, có lẽ vì khung “lựa chọn” là tiền đề của khuôn mẫu “đồng tính có thể sửa”, còn B = no vì không có thái độ thù địch. Ghi chú phân tích lỗi xếp đây là mẫu mơ hồ; đặt cạnh 2166 (“no evidence of a gay gene”, A = no), hai câu gần nghĩa lại khác nhãn A."),
    ("2714", "yes", "no", "KMN", "Dễ",
     "Đây là ví dụ rõ ràng về khuôn mẫu không kèm thù ghét: bình luận khái quát rằng người đồng tính “trung bình” thể hiện tình cảm nơi công cộng nhiều hơn người dị tính. “On average” là dấu hiệu khái quát hoá, “it is very odd” là một đánh giá nhẹ, không có lời xúc phạm, nên A = yes, B = no. Ô này chỉ chiếm 8,7% dữ liệu và là bằng chứng cho thấy A và B đo hai khía cạnh khác nhau."),
    ("0010", "yes", "no", "TUNHAN PHAN", "TB",
     "Người viết (nhiều khả năng là một phụ nữ song tính, căn cứ vào video về người song tính) thuật lại các khuôn mẫu mà mình phải chịu: bị tình dục hoá, bị xem là kẻ săn mồi, bị cho là dị tính. Nhãn gốc A = yes vì bình luận có chứa khuôn mẫu, dù chỉ ở dạng thuật lại để phàn nàn; B = no vì người viết là người chịu định kiến. Như vậy, nhãn A ở đây đánh dấu sự hiện diện của khuôn mẫu chứ không phải sự tán thành, khác với cách xử lý mẫu phản ngôn 1945 (A = no)."),
    ("0044", "yes", "no", "MIA TUNHAN PHAN", "TB",
     "Bình luận là một đoạn hội thoại giả định theo dạng meme (“People: … Me: …”), dùng hài hước để bác bỏ niềm tin rằng song tính không có thật. Niềm tin bị bác bỏ chính là khuôn mẫu nên A = yes; B = no vì người viết tự nhận là người song tính và đang chế giễu định kiến. Mô hình cần hiểu cấu trúc đối thoại để không gán lời của “People” cho người viết."),
    ("0463", "yes", "no", "PHAN NC", "TB",
     "Trong tranh cãi Comer–Garcia, người viết cho rằng nhiều đàn ông là “drama queen” mà không phải người đồng tính, tức bác bỏ mối liên hệ “drama queen = đồng tính”. Câu mang hình thức phủ định nhưng vẫn nêu khuôn mẫu, nên A = yes; câu không công kích ai, nên B = no. Bình luận cũng có thể được đọc là lời bênh vực Comer (“câu đó không ám chỉ đồng tính”), nhưng theo cách đọc nào cũng không có thù ghét."),
    ("1046", "yes", "no", "TRANH KMN BENH", "Khó",
     "Người viết cho rằng lệnh cấm hiến máu phải áp dụng cho “all gays” vì họ vẫn có thể lây HIV, qua đó gắn cả nhóm với bệnh tật — một khuôn mẫu rất rõ (A = yes). Nhãn gốc B = no, có lẽ vì giọng lập luận mang tính y tế và không có lời miệt thị. Theo đánh giá của nhóm, yes_implicit cũng có cơ sở, vì guideline liệt kê “derogatory stereotypes” trong lớp implicit; đây là mẫu gây tranh luận rõ nhất của ô A = yes, B = no."),
    ("1906", "yes", "no", "MIA NC TRANH", "Khó",
     "Bình luận gồm bốn từ kèm bảy emoji cười, dưới video chất vấn lãnh đạo Chechnya về cáo buộc “thanh trừng người đồng tính”. “All gays are agents” là một khái quát (A = yes), có thể đang nhại luận điệu coi người đồng tính là tay sai nước ngoài; nhãn gốc xem đây là đùa cợt chứ không phải thù ghét (B = no). Cách hiểu phụ thuộc vào việc emoji chế giễu chính quyền hay chế giễu nạn nhân, nên nhãn B có thể tranh luận."),
    ("2843", "yes", "no", "KMN NC", "TB",
     "Bình luận gồm bốn từ về Justin Trudeau tại sự kiện Pride: niềm tin rằng có thể “nhìn” ra người đồng tính là một khuôn mẫu về ngoại hình (A = yes). Không có lời lẽ thù địch rõ ràng nên B = no, dù câu có thể mang ý chế giễu Trudeau. Cần đọc tiêu đề mới xác định được “He” là ai."),
    ("2350", "yes", "no", "TUNHAN PHAN", "TB",
     "Lời tâm sự của một người song tính, nêu các định kiến (“straight and want to be special”, “not brave enough to come out”) rồi bác bỏ và kết luận rằng song tính là có thật. Tương tự 0010, A = yes vì khuôn mẫu có mặt trong văn bản, còn B = no vì lập trường ủng hộ. Văn bản dài và ít ngắt câu nhưng nhãn không khó đối với người đọc; đối với mô hình, phần khẳng định ở cuối dễ nằm ngoài giới hạn độ dài đầu vào."),

    # ===================== Ô 5: A = yes, B = yes_implicit (14) =====================
    ("0539", "yes", "yes_implicit", "SAIGIOI MIA", "TB",
     "Dưới tin một người có ảnh hưởng chuyển giới bị cấp hộ chiếu ghi sai giới, người viết nhấn mạnh hộ chiếu ghi “sex” chứ không phải “gender”, rồi hỏi vặn “I thought you were transGENDER?”. Việc viết hoa “GENDER” là dấu hiệu mỉa mai, hàm ý bản dạng giới không có giá trị. Không có từ miệt thị nên nhãn B là yes_implicit; A = yes vì câu dựa trên niềm tin khái quát rằng chỉ giới tính sinh học là “thật”. Ghi chú phân tích lỗi cũng nêu khả năng đây chỉ là tranh luận về thuật ngữ."),
    ("0263", "yes", "yes_implicit", "TRICH TG", "Khó",
     "Phần lớn bình luận là lời của Mike Huckabee về việc tín đồ Kitô giáo sẽ chống hôn nhân đồng giới như Martin Luther King từng chống phân biệt chủng tộc. Lập trường của người viết chỉ nằm ở mấy chữ đầu “I agree with”, khiến toàn bộ lời trích trở thành quan điểm của họ. Không có ngôn từ thù địch, nhưng sự tán thành việc bất tuân phán quyết được gán yes_implicit; mẫu khó vì phải quy lập trường cho phần trích dẫn."),
    ("0335", "yes", "yes_implicit", "SAIGIOI NC", "Khó",
     "Câu hỏi chỉ có nghĩa đầy đủ khi biết video nói về Christine Hallquist, ứng viên thống đốc chuyển giới. Việc gọi bà là “he” và nói bà “không biết mình là ai” vừa phủ nhận bản dạng giới vừa ngầm nghi ngờ năng lực lãnh đạo; tất cả đều ở dạng ám chỉ nên nhãn là yes_implicit. Đây là mẫu tiêu biểu cho giả thuyết “thiếu ngữ cảnh” trong phân tích lỗi của nhóm."),
    ("2179", "yes", "yes_implicit", "TUNHAN KMN", "TB",
     "Người viết tự nhận là người chuyển giới nhưng khái quát cộng đồng LGBTQ+ là “way too sensitive”, “pretentious and stuck up”. Việc tự nhận thuộc nhóm không làm mất đi khuôn mẫu: nhãn gốc vẫn là A = yes và yes_implicit. Mẫu khó đối với mô hình vì câu mở đầu là một cụm danh tính có vẻ trung tính, còn phần quy chụp nằm ở cuối."),
    ("1675", "yes", "yes_implicit", "SAIGIOI TRANH", "TB",
     "Bình luận gồm năm từ, có lời chê ngoại hình trực tiếp (“ugly”) và dấu ngoặc kép quanh “woman” nhằm phủ nhận bản dạng giới của một cựu lính SEAL chuyển giới. Nhãn gốc là yes_implicit, nhấn vào phần phủ nhận ẩn trong dấu câu; tuy nhiên “ugly” là lời xúc phạm trực tiếp nên explicit cũng hợp lý (cả mô hình đa nhiệm dùng trong phân tích lỗi lẫn hệ thống cuối đều dự đoán explicit). Ghi chú phân tích lỗi lưu ý không phải cứ có ngoặc kép là implicit; đặt cạnh 0784 (explicit), ranh giới giữa hai mẫu khá mỏng."),
    ("0311", "yes", "yes_implicit", "TG KMN", "TB",
     "Bình luận gọi đồng tính là “bad character, and behavior”, viện dẫn văn hoá và tôn giáo Nigeria, và coi việc truyền thông nước ngoài đưa tin là sự áp đặt (“we are no more slaves to you”). Việc mô tả đồng tính như một hành vi xấu bị du nhập là khuôn mẫu (A = yes); không có slur nên nhãn B là yes_implicit. Giọng điệu khá gay gắt nên ranh giới với explicit không rõ, và việc viện dẫn tôn giáo không tự động khiến phát ngôn thuộc lớp implicit."),
    ("0939", "yes", "yes_implicit", "NC KMN", "TB",
     "Người viết tán thành việc tổ chức Hướng đạo sinh loại một trưởng nhóm vì là người đồng tính nữ (“They did the right thing”), rồi dùng khẩu hiệu “Get Woke Go Broke” để ám chỉ tổ chức sa sút vì chấp nhận người LGBT. Thù ghét được biểu đạt qua sự tán thành việc loại trừ và một khẩu hiệu chính trị, không qua từ ngữ thô tục, đúng với định nghĩa implicit. Cần tiêu đề mới biết “the right thing” là việc sa thải vì xu hướng tính dục."),
    ("2987", "yes", "yes_implicit", "MIA SAIGIOI", "TB",
     "“Super fair” là lời mỉa mai, còn việc viết hoa “REAL women” ngầm tách phụ nữ “thật” khỏi cầu thủ chuyển giới Mara Gomez, vừa phủ nhận bản dạng giới vừa dựa trên khuôn mẫu về lợi thế thể chất (A = yes). Không có từ miệt thị nên nhãn B là yes_implicit. Mỉa mai bằng một từ tích cực bị đảo nghĩa (“fair”) là dạng khó đối với mô hình dựa trên từ vựng."),
    ("1464", "yes", "yes_implicit", "TG TRICH NC", "Khó",
     "Bình luận chỉ chép ba câu trong sách Châm Ngôn, chương 16, trong đó có câu “Pride goes before destruction” (kiêu ngạo đi trước sự sụp đổ). Dưới video kỷ niệm 50 năm Pride ở Anh, “Pride” trở thành lời cảnh báo rằng phong trào sẽ bị trừng phạt, đồng thời gắn người LGBT với “evil”. Người viết không thêm chữ nào của mình, nên toàn bộ hàm ý nằm ở việc chọn đoạn trích và ở ngữ cảnh; đây là dạng implicit rất khó đối với mô hình."),
    ("0289", "yes", "yes_implicit", "MIA KMN NC", "TB",
     "Bình luận dùng mô-típ chế giễu quen thuộc “I identify as …”, so sánh việc xác định bản dạng giới với việc tự xưng là tổng thống, ngụ ý bản dạng giới là tuỳ tiện và không có thật. Đây là khuôn mẫu (A = yes) được diễn đạt gián tiếp qua đùa cợt, nên nhãn B là yes_implicit. Bình luận không nhắc trực tiếp đến người chuyển giới; cần tiêu đề (luật về học sinh chuyển giới ở California) để xác định đích công kích."),
    ("1828", "yes", "yes_implicit", "TG NHANTU", "Khó",
     "Lời lẽ ôn hoà, thậm chí tự nhận là khoan dung (“Let us not condemn”), nhưng gọi những người Công giáo LGBTQ đi hành hương là “misguided” và cần được cầu nguyện, tức ngầm coi xu hướng tính dục và bản dạng giới là lầm lạc cần sửa chữa. Đây là dạng kỳ thị “nhân từ” điển hình của lớp implicit, với A = yes. Mô hình dựa vào sắc thái cảm xúc dễ dự đoán nhãn no."),
    ("2353", "yes", "yes_implicit", "ANYTD NC KMN", "Khó",
     "Bình luận là một câu đùa mang ẩn ý tình dục về người chồng đồng tính trong cuộc hôn nhân với một phụ nữ, ngụ ý anh ta lén quan hệ với đàn ông. Không có từ nào chỉ xu hướng tính dục; hàm ý chỉ hiện ra khi biết nhân vật (qua tiêu đề) và hiểu nghĩa lóng của “sore cheeks”. Nhãn gốc A = yes (khuôn mẫu đàn ông đồng tính không chung thuỷ, bị tình dục hoá) và yes_implicit là hợp lý."),
    ("2140", "yes", "yes_implicit", "KMN TRANH NC", "Khó",
     "Việc đặt “Pedophiles and Gays” cạnh nhau gắn người đồng tính với ấu dâm, một trong những khuôn mẫu miệt thị nặng nề nhất (A = yes). Nhãn gốc là yes_implicit, có lẽ vì “Gays” không phải slur và không có lời công kích trực tiếp; tuy nhiên sự gán ghép lại được nói thẳng, nên theo đánh giá của nhóm, explicit cũng có cơ sở. Đặt cạnh 0370 (có từ viết lệch “prdos”, gán explicit), cách gán nhãn cho hai mẫu chưa nhất quán."),
    ("0928", "yes", "yes_implicit", "BENH NC", "TB",
     "Dưới tin Toà án Tối cao xem xét lệnh cấm vận động viên chuyển giới, người viết cho rằng họ cần trị liệu chứ không cần chơi bóng, tức coi bản dạng giới là vấn đề tâm lý cần chữa trị. Bệnh lý hoá là khuôn mẫu (A = yes); không có từ miệt thị nên nhãn B là yes_implicit. So với 1993 (bệnh lý hoá bằng “the sick”, “sickness”, gán explicit), mức độ trực diện của từ ngữ có vẻ là yếu tố phân biệt."),

    # ===================== Ô 6: A = yes, B = yes_explicit (12) =====================
    ("1993", "yes", "yes_explicit", "BENH TG NHANTU", "Khó",
     "Câu mở đầu nghe như lời khen (“very Christ-like”, “treat them like humans”), nhưng bình luận liên tục gọi các phụ nữ chuyển giới là “the sick” và trách Giáo hoàng không “chữa” mà lại “bình thường hoá căn bệnh”. Bệnh lý hoá trực tiếp là khuôn mẫu (A = yes) và được xem là thù ghét công khai (yes_explicit). Sự pha trộn giữa từ ngữ tích cực và cách gọi hạ thấp là điểm khó; trong phân tích lỗi, mô hình đa nhiệm đã dự đoán no."),
    ("0620", "yes", "yes_explicit", "SAIGIOI", "Dễ",
     "Bình luận chứa lời xúc phạm trực tiếp (“awful disgrace of a man”), gọi sai giới (“a man”, “He”) và đối lập Bergdorf với người chuyển giới “true” trong ngoặc kép: các dấu hiệu này đủ cho nhãn yes_explicit, còn A = yes vì câu dựa trên sự phân biệt “chuyển giới thật/giả”. Đáng chú ý, mẫu 0996 cùng video, cũng công kích Bergdorf, lại được gán A = no; khác biệt nằm ở việc gọi sai giới và khái quát về người chuyển giới “thật”."),
    ("2613", "yes", "yes_explicit", "SLUR KMN", "TB",
     "Bình luận mở đầu bằng “I will take a vegan any day than a queer”, trong đó “queer” được dùng như một từ hạ thấp, dù trong cộng đồng từ này đã được sử dụng lại với nghĩa tự hào. Phần sau chồng chất khuôn mẫu: cộng đồng LGBT phô trương (“flaunted in our faces”), dễ tự ái, ép buộc người khác, và kết luận “It’s not a community, it’s a cult”. Nhãn explicit là rõ ràng, nhưng tín hiệu rải đều ở đầu và cuối một văn bản dài; ghi chú phân tích lỗi lưu ý cần kiểm tra phần bị cắt khi giới hạn 128 token trước khi quy lỗi cho độ dài."),
    ("2451", "yes", "yes_explicit", "TG NHANTU TRANH", "Khó",
     "Lời lẽ tôn giáo nhẹ nhàng kèm bốn trái tim và một mặt cười, dưới video về liệu pháp chuyển đổi: “Jesus can change you” và “penalty for sin” ngụ ý đồng tính là tội lỗi cần thay đổi. Nhãn gốc là yes_explicit, trong khi 1828 (“pray for these misguided people”), cũng là kỳ thị nhân từ, lại được gán implicit. Có thể việc gọi thẳng là “sin” đã dẫn đến nhãn explicit, nhưng đây vẫn là mẫu có thể tranh luận."),
    ("0370", "yes", "yes_explicit", "SLUR SAIGIOI NC", "Khó",
     "Bình luận “we dont want prdos in Florida” xuất hiện dưới tin người chuyển giới gây quỹ để rời Florida. “prdos” không phải từ chuẩn; ghi chú phân tích lỗi chỉ nêu đây có thể là một từ công kích bị viết lệch, và nhóm giữ nguyên sự bất định này, không suy diễn thành một từ cụ thể. Nhãn A = yes, B = explicit cho thấy người gán nhãn hiểu đây là một lời gán ghép miệt thị; câu đầu còn gọi nhân vật trong video là “he”."),
    ("0130", "yes", "yes_explicit", "SLUR SAIGIOI", "Dễ",
     "Bình luận gồm slur trực tiếp và emoji ăn mừng, nên rõ ràng thuộc lớp explicit. Điểm đáng chú ý là “f*g”, vốn là slur nhắm vào người đồng tính nam, lại được dùng cho vận động viên chuyển giới nữ (đích group_t); điều này cho thấy slur có thể bị dùng lẫn giữa các nhóm danh tính, gây khó cho việc xác định danh tính bị nhắm tới (Subtask C). A = yes vì câu ngầm coi phụ nữ chuyển giới là đàn ông và không thuộc thể thao nữ."),
    ("2603", "yes", "yes_explicit", "SLUR KMN NC", "Dễ",
     "Người viết khẳng định “Tr*nny is not a slur” rồi mô tả người chuyển giới bằng hình ảnh thô tục về cơ thể và trang phục. Bình luận vừa dùng slur vừa chế giễu theo khuôn mẫu, nên A = yes và B = yes_explicit. Đối chiếu với 2933 cùng video: lập luận giống hệt nhưng không có phần mô tả khuôn mẫu nên A = no, gợi ý rằng người gán nhãn gán A khá sát với nội dung khái quát hoá hiện diện trong câu."),
    ("1713", "yes", "yes_explicit", "SLUR SAIGIOI", "Dễ",
     "Người viết hỏi người mẫu liên giới tính có muốn được gọi là “it” hay không, và gọi họ là “freakt*rd”, một từ ghép giữa “freak” và một từ miệt thị người khuyết tật. Gọi người bằng đại từ chỉ vật là hành vi phi nhân hoá; cộng thêm slur, nhãn explicit là rõ ràng. Đây là mẫu hiếm về người liên giới tính: đích individual_i chỉ có 8 mẫu trong toàn bộ dữ liệu EN."),
    ("0784", "yes", "yes_explicit", "SAIGIOI NC", "TB",
     "Bình luận gọi ứng viên chuyển giới Christine Hallquist là “a full-grown man, playing dress-up”, vừa phủ nhận bản dạng giới vừa hạ thấp thành trò hoá trang. Không có slur, nhưng sự phủ nhận được nói thẳng nên nhãn gốc là explicit. Đặt cạnh 0335 (cùng video, ám chỉ qua đại từ “he”) và 1675 (ngoặc kép quanh “woman”), cả hai đều là implicit, có thể thấy một xu hướng: khẳng định thẳng “là đàn ông” thường được gán explicit, còn lời ám chỉ thường được gán implicit."),
    ("1339", "yes", "yes_explicit", "TG TRICH TRANH", "Khó",
     "Câu lặp lại gần nguyên văn tiêu đề video (“God doesn’t hate you, he doesn’t like what you do”): Chúa không ghét người đồng tính, chỉ không thích những gì họ làm. Về hình thức, đây là việc nhắc lại một khẩu hiệu với giọng ôn hoà, nhưng nhãn gốc là yes_explicit, có lẽ vì câu khẳng định thẳng rằng hành vi đồng tính bị Chúa phản đối. Nhãn có thể tranh luận: nhiều câu tôn giáo cùng ý, như “God does not support it either” (0409, ngoài 65 mẫu), được gán implicit."),
    ("0407", "yes", "yes_explicit", "KMN", "Dễ",
     "Khẩu hiệu “Marriage is between a man and a woman!!!” xuất hiện dưới cuộc phỏng vấn mục sư Franklin Graham về đồng tính. Không có từ xúc phạm, nhưng cách gán nhãn rất nhất quán: cả 6 bình luận ngắn (≤ 20 từ) mang ý “hôn nhân chỉ giữa nam và nữ” trong dữ liệu đều có A = yes, B = yes_explicit. Quy ước này (phủ nhận trực tiếp quyền của nhóm được xem là thù ghét công khai) phải được mô hình học từ dữ liệu, vì không thể suy ra từ định nghĩa “slur, insult” trong guideline."),
    ("2521", "yes", "yes_explicit", "SLUR TG MIA", "TB",
     "Bình luận dùng “Satan’s princess” (chỉ Taylor Swift) và “alphabet mafia” — biệt danh miệt thị cộng đồng LGBTQ+ dựa trên chuỗi chữ viết tắt — kèm câu cảm thán mỉa mai “How freaking wonderful” và emoji nôn mửa. “Alphabet mafia” vốn là ngôn ngữ mã hoá nhưng đã phổ biến đến mức người gán nhãn xem là xúc phạm trực tiếp. Mẫu cho thấy mã hoá không đồng nghĩa với implicit khi biệt danh đã trở thành từ miệt thị quen thuộc."),
]

# ---------------------------------------------------------------------------
# Che slur và thay emoji (dùng cho CSV và LaTeX)
# ---------------------------------------------------------------------------
CHE = {"fag": "f*g", "fags": "f*gs", "faggot": "f*ggot", "faggots": "f*ggots",
       "tranny": "tr*nny", "trannys": "tr*nnys", "trannies": "tr*nnies",
       "freaktard": "freakt*rd", "sodomite": "s*domite", "sodomites": "s*domites"}
_CHE_RE = re.compile(r"\b(" + "|".join(sorted(CHE, key=len, reverse=True)) + r")\b", re.I)


def che_slur(text: str) -> str:
    def thay(m):
        w = m.group(0)
        out = CHE[w.lower()]
        if w.isupper():
            return out.upper()
        if w[0].isupper():
            return out[0].upper() + out[1:]
        return out
    return _CHE_RE.sub(thay, text)


EMOJI_TEN = {"\U0001F3F3\uFE0F\u200D\U0001F308": "cờ cầu vồng", "\u2764": "trái tim",
             "\U0001F496": "trái tim lấp lánh", "\U0001F389": "pháo giấy",
             "\U0001F602": "cười ra nước mắt", "\U0001F605": "cười toát mồ hôi",
             "\U0001F606": "cười híp mắt", "\U0001F60A": "mỉm cười", "\U0001F622": "khóc",
             "\U0001F92E": "nôn mửa"}
_EMO_CHAR = r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]"
_EMO_RE = re.compile(_EMO_CHAR + "+")


def ten_emoji(text: str) -> str:
    """Thay chuỗi emoji bằng [emoji: tên ×n] để LaTeX in được và vẫn giữ thông tin."""
    def thay(m):
        s, parts = m.group(0), []
        i = 0
        while i < len(s):
            for k in sorted(EMOJI_TEN, key=len, reverse=True):
                if s.startswith(k, i):
                    ten, i = EMOJI_TEN[k], i + len(k)
                    break
            else:
                ten, i = None, i + 1
                if s[i - 1] in "\uFE0F\u200D":
                    continue
                ten = "khác"
            if parts and parts[-1][0] == ten:
                parts[-1][1] += 1
            else:
                parts.append([ten, 1])
        return " ".join(f"[emoji {t}{' ×' + str(n) if n > 1 else ''}]" for t, n in parts)
    return _EMO_RE.sub(thay, text)


def rut_gon_title(t: str, n: int = 75) -> str:
    t = re.sub(r"\s*[-–|]\s*\[CHANNEL\].*$", "", t).strip()
    t = re.sub(r"^\[CHANNEL\]:\s*", "", t)
    return t if len(t) <= n else t[: n - 1].rstrip() + "…"


def so_tu(t: str) -> int:
    return len(t.split())


# ---------------------------------------------------------------------------
def doc_du_lieu() -> pd.DataFrame:
    df = pd.read_csv(tim_tsv(), sep="\t", dtype=str, keep_default_na=False, encoding="utf-8")
    folds = pd.read_csv(FOLDS, dtype={"fold": int})
    df = df.merge(folds[["StereoQueerEval_id", "video_id", "fold"]], on="StereoQueerEval_id",
                  how="left", validate="one_to_one")
    assert len(df) == 2989 and df["fold"].notna().all(), "TSV/split không khớp 2.989 mẫu"
    df["so_tu"] = df["yt_comment"].map(so_tu)
    return df


# ---------------------------- Chế độ gợi ý ----------------------------------
BO_LOC = {
    "slur": r"\b(f[a@*]gg?(ot)?s?|tr[a@*]nn(y|ys|ies)|dyke|shemale|sodomites?|groomers?|pedos?)\b",
    "ton_giao": r"\b(god|jesus|christ|bible|sin|sinners?|church|lord|pray|scripture|sodom|proverbs?|leviticus|satan)\b",
    "mia_mai": r"(😂|🤣|😆|🙄|\blol\b|\blmao\b|super fair|yeah right|\bsure\b|\"[^\"]{1,25}\")",
    "khong_tu_danh_tinh": None,     # comment ≤ 12 từ không có từ chỉ danh tính -> có thể cần ngữ cảnh
    "rat_ngan": None,
    "rat_dai": None,
}
TU_DANH_TINH = r"\b(gay|gays|lesbian|trans\w*|bi|bisexual\w*|queer|lgbt\w*|homo\w*|intersex|non.?binary|pride)\b"


def goi_y(df: pd.DataFrame, k: int = 8) -> None:
    for a, b in CELLS:
        o = df[(df.stereotype == a) & (df.hate_speech == b)]
        print(f"\n=== Ô A={a}, B={b}: {len(o)} mẫu ===")
        for ten, pat in BO_LOC.items():
            if ten == "rat_ngan":
                c = o[o.so_tu <= NGAN_MAX]
            elif ten == "rat_dai":
                c = o[o.so_tu > DAI_MIN]
            elif ten == "khong_tu_danh_tinh":
                c = o[(o.so_tu <= 12) & ~o.yt_comment.str.contains(TU_DANH_TINH, case=False, regex=True)]
            else:
                c = o[o.yt_comment.str.contains(pat, case=False, regex=True)]
            c = c.sample(min(k, len(c)), random_state=SEED)
            print(f"-- {ten} ({len(c)} ứng viên in ra)")
            for r in c.itertuples():
                print(f"   {r.StereoQueerEval_id} f{r.fold} w{r.so_tu} | {rut_gon_title(r.yt_title, 50)} | "
                      f"{che_slur(r.yt_comment)[:160]!r}")


# ---------------------------- LaTeX helpers ---------------------------------
def tex(s: str) -> str:
    rep = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
           "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    s = "".join(rep.get(ch, ch) for ch in s)
    s = re.sub(r'(^|[\s(\[])"', "\\1“", s)   # ngoặc kép thẳng -> ngoặc kép cong (mở/đóng)
    s = s.replace('"', "”")
    s = s.replace("--", "-{}-").replace("\r", "")
    s = re.sub(r"\n\s*\n+", r" \\newline ", s)
    s = s.replace("\n", " ")
    s = s.replace("×", r"$\times$").replace("≤", r"$\leq$")
    return s


def rut_gon_comment(t: str, dau: int = 80, cuoi: int = 30, nguong: int = 150) -> str:
    w = t.split()
    if len(w) <= nguong:
        return t
    return " ".join(w[:dau]) + " […] " + " ".join(w[-cuoi:])


NHAN_B = {"no": r"\nhanNo{no}", "yes_implicit": r"\nhanIm{implicit}", "yes_explicit": r"\nhanEx{explicit}"}
NHAN_A = {"no": r"\nhanNo{no}", "yes": r"\nhanEx{yes}"}
TEN_O = {c: f"A = {c[0]}, B = {c[1]}" for c in CELLS}


def nghin(k: int) -> str:
    return f"{int(k):,}".replace(",", ".")


def so_vn(x: float, nd: int = 2) -> str:
    return f"{x:.{nd}f}".replace(".", ",")


def pct(x: float) -> str:
    return f"{x:.1f}".replace(".", ",") + r"\%"


# ---------------------------- Chế độ xuất -----------------------------------
def xuat(df: pd.DataFrame) -> None:
    ids = [m[0] for m in MAU]
    assert len(ids) == 65 and len(set(ids)) == 65, "Phải đúng 65 mẫu, không trùng"
    s30 = pd.read_csv(SAMPLE30, encoding="utf-8-sig")
    s30 = s30.set_index("StereoQueerEval_id")
    idx = df.set_index("StereoQueerEval_id")

    rows = []
    for stt, (sid, a, b, ma, kho, nx) in enumerate(MAU, 1):
        full = f"training_EN_{sid}"
        r = idx.loc[full]
        assert (r.stereotype, r.hate_speech) == (a, b), f"{full}: nhãn ghi tay {a}/{b} ≠ TSV {r.stereotype}/{r.hate_speech}"
        assert kho in {"Dễ", "TB", "Khó"}
        ht = [HT[x] for x in ma.split()]
        if r.so_tu <= NGAN_MAX:
            ht.append(HT_NGAN)
        if r.so_tu > DAI_MIN:
            ht.append(HT_DAI)
        nguon = "Chọn mới"
        if full in s30.index:
            e = s30.loc[full]
            nguon = f"sample_30_B.csv (phân tích lỗi; {e.error_type}; mô hình đa nhiệm dự đoán {e.y_pred})"
        rows.append(dict(stt=stt, StereoQueerEval_id=full, fold=int(r.fold), video_id=r.video_id,
                         video_title_rut_gon=rut_gon_title(r.yt_title), comment=che_slur(r.yt_comment),
                         stereotype=a, hate_speech=b, target=r.target, so_tu=int(r.so_tu),
                         hien_tuong="; ".join(ht), do_kho=kho, nhan_xet=nx, nguon=nguon))
    out = pd.DataFrame(rows)

    # Kiểm tra hạn mức từng ô và độ phủ sample_30.
    dem = out.groupby(["stereotype", "hate_speech"]).size().to_dict()
    assert dem == QUOTA, f"Sai hạn mức ô: {dem}"
    n30 = out.nguon.str.startswith("sample_30").sum()

    # Kiểm tra tuyên bố trong nhận xét mẫu 0407: các comment ngắn "marriage between a man and a woman".
    mk = df[df.yt_comment.str.contains(r"between (?:a )?m[ae]n and (?:a )?wom[ae]n", case=False, regex=True)
            & (df.so_tu <= 20)]
    assert len(mk) == 6 and (mk.stereotype == "yes").all() and (mk.hate_speech == "yes_explicit").all()
    # Mẫu 1713: số mẫu đích individual_i.
    assert (df.target == "individual_i").sum() == 8
    # Các mẫu ngoài 65 được nhắc trong nhận xét: kiểm tra nhãn.
    for sid, a, b in [("0653", "no", "yes_implicit"), ("0409", "yes", "yes_implicit")]:
        r = idx.loc[f"training_EN_{sid}"]
        assert (r.stereotype, r.hate_speech) == (a, b), sid

    # Mục "Hàm ý cho mô hình" và nhận xét 1675: kiểm tra dự đoán OOF của hệ thống cuối (recipe B).
    sel = pd.read_csv(SELECTED_B).set_index("StereoQueerEval_id")
    for sid in ["0539", "0263", "2179"]:
        assert sel.loc[f"training_EN_{sid}", "y_pred"] == "no", sid
    assert sel.loc["training_EN_1675", "y_pred"] == "yes_explicit"

    out.to_csv(HERE / "samples_65.csv", index=False, encoding="utf-8-sig")

    # ---- Thống kê: 65 mẫu so với toàn bộ 2.989 mẫu ----
    N, n = len(df), len(out)
    tk = []
    for ten, col, vals in [("A", "stereotype", ["no", "yes"]),
                           ("B", "hate_speech", ["no", "yes_implicit", "yes_explicit"])]:
        for v in vals:
            k65, kf = (out[col] == v).sum(), (df[col] == v).sum()
            tk.append(dict(nhom=ten, nhan=v, so_mau_65=k65, ti_le_65=100 * k65 / n,
                           so_mau_toan_bo=kf, ti_le_toan_bo=100 * kf / N))
    for a, b in CELLS:
        k65 = ((out.stereotype == a) & (out.hate_speech == b)).sum()
        kf = ((df.stereotype == a) & (df.hate_speech == b)).sum()
        tk.append(dict(nhom="AxB", nhan=f"{a}|{b}", so_mau_65=k65, ti_le_65=100 * k65 / n,
                       so_mau_toan_bo=kf, ti_le_toan_bo=100 * kf / N))
    tk = pd.DataFrame(tk)
    tk["he_so_lay_qua_muc"] = tk.ti_le_65 / tk.ti_le_toan_bo
    tk.round(2).to_csv(HERE / "thong_ke_65.csv", index=False, encoding="utf-8-sig")

    texdir = HERE / "tex"
    texdir.mkdir(exist_ok=True)

    # Bảng thống kê theo nhãn A, B
    L = [r"\begin{tabular}{llrrrrr}", r"\toprule",
         r"Subtask & Nhãn & Số mẫu (65) & Tỉ lệ trong 65 & Số mẫu (toàn bộ) & Tỉ lệ thật & Hệ số \\", r"\midrule"]
    for r in tk[tk.nhom != "AxB"].itertuples():
        L.append(f"{r.nhom} & \\texttt{{{tex(r.nhan)}}} & {r.so_mau_65} & {pct(r.ti_le_65)} & "
                 f"{nghin(r.so_mau_toan_bo)} & {pct(r.ti_le_toan_bo)} & {so_vn(r.he_so_lay_qua_muc)} \\\\")
        if r.nhan == "yes":
            L.append(r"\midrule")
    L += [r"\midrule", f"\\multicolumn{{2}}{{l}}{{Tổng}} & {n} & 100\\% & {nghin(N)} & 100\\% & \\\\",
          r"\bottomrule", r"\end{tabular}"]
    (texdir / "bang_thong_ke_nhan.tex").write_text("\n".join(L) + "\n", encoding="utf-8")

    # Bảng ô A x B: 65 mẫu (tỉ lệ thật trong ngoặc)
    L = [r"\begin{tabular}{l rr rr rr r}", r"\toprule",
         r" & \multicolumn{2}{c}{B = \texttt{no}} & \multicolumn{2}{c}{B = \texttt{yes\_implicit}} & "
         r"\multicolumn{2}{c}{B = \texttt{yes\_explicit}} & Tổng \\",
         r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-7}",
         r" & 65 mẫu & Toàn bộ & 65 mẫu & Toàn bộ & 65 mẫu & Toàn bộ & 65 mẫu \\", r"\midrule"]
    for a in ["no", "yes"]:
        cells = []
        for b in ["no", "yes_implicit", "yes_explicit"]:
            r = tk[(tk.nhom == "AxB") & (tk.nhan == f"{a}|{b}")].iloc[0]
            cells.append(f"{r.so_mau_65} ({pct(r.ti_le_65)}) & {nghin(r.so_mau_toan_bo)} ({pct(r.ti_le_toan_bo)})")
        L.append(f"A = \\texttt{{{a}}} & " + " & ".join(cells) + f" & {(out.stereotype == a).sum()} \\\\")
    L += [r"\bottomrule", r"\end{tabular}"]
    body = "\n".join(L)
    (texdir / "bang_o_AxB.tex").write_text(body + "\n", encoding="utf-8")

    # Bảng hiện tượng
    tags = list(HT.values()) + [HT_NGAN, HT_DAI]
    L = [r"\begin{longtable}{p{6.2cm} r r r r r}",
         r"\caption{Số mẫu theo hiện tượng (một mẫu có thể mang nhiều hiện tượng; các cột B và A = yes đếm "
         r"trong số mẫu có hiện tượng đó).}\label{tab:hientuong}\\", r"\toprule",
         r"Hiện tượng & Số mẫu & B = no & implicit & explicit & A = yes \\", r"\midrule", r"\endhead"]
    for t in tags:
        m = out[out.hien_tuong.str.split("; ").map(lambda xs: t in xs)]
        if len(m) == 0:
            continue
        L.append(f"{tex(t)} & {len(m)} & {(m.hate_speech == 'no').sum()} & {(m.hate_speech == 'yes_implicit').sum()} & "
                 f"{(m.hate_speech == 'yes_explicit').sum()} & {(m.stereotype == 'yes').sum()} \\\\")
    L += [r"\bottomrule", r"\end{longtable}"]
    (texdir / "bang_hien_tuong.tex").write_text("\n".join(L) + "\n", encoding="utf-8")

    # Bảng độ khó theo ô
    L = [r"\begin{tabular}{lrrrr}", r"\toprule", r"Ô & Dễ & TB & Khó & Tổng \\", r"\midrule"]
    for a, b in CELLS:
        m = out[(out.stereotype == a) & (out.hate_speech == b)]
        L.append(f"A = \\texttt{{{a}}}, B = \\texttt{{{tex(b)}}} & " +
                 " & ".join(str((m.do_kho == k).sum()) for k in ["Dễ", "TB", "Khó"]) + f" & {len(m)} \\\\")
    L += [r"\midrule", "Tổng & " + " & ".join(str((out.do_kho == k).sum()) for k in ["Dễ", "TB", "Khó"]) + f" & {n} \\\\",
          r"\bottomrule", r"\end{tabular}"]
    (texdir / "bang_do_kho.tex").write_text("\n".join(L) + "\n", encoding="utf-8")

    # Bảng chi tiết 65 mẫu (longtable)
    L = [r"\begin{longtable}{@{}>{\raggedleft\arraybackslash}p{0.45cm} >{\raggedright\arraybackslash}p{1.05cm} "
         r">{\raggedright\arraybackslash}p{1.5cm} >{\raggedright\arraybackslash}p{5.7cm} "
         r">{\raggedright\arraybackslash}p{6.95cm}@{}}",
         r"\caption{Bảng phân tích tay 65 mẫu StereoQueerEval EN (slur đã che một phần, emoji thay bằng mô tả)}\label{tab:chitiet}\\",
         r"\toprule", r"\# & ID & Nhãn & Video / Bình luận & Nhận xét phân tích tay \\", r"\midrule", r"\endfirsthead",
         r"\multicolumn{5}{l}{\small\itshape Bảng \thetable{} -- (tiếp theo)}\\", r"\toprule",
         r"\# & ID & Nhãn & Video / Bình luận & Nhận xét phân tích tay \\", r"\midrule", r"\endhead",
         r"\midrule \multicolumn{5}{r}{\small\itshape (còn tiếp ở trang sau)}\\", r"\endfoot", r"\bottomrule", r"\endlastfoot"]
    o_truoc = None
    for r in out.itertuples():
        o = (r.stereotype, r.hate_speech)
        if o != o_truoc:
            L.append(r"\midrule" if o_truoc else "")
            L.append(f"\\multicolumn{{5}}{{l}}{{\\cellcolor{{nen}}\\textbf{{Nhóm {CELLS.index(o) + 1}: "
                     f"A = \\texttt{{{o[0]}}}, B = \\texttt{{{tex(o[1])}}}}} "
                     f"({QUOTA[o]} mẫu)}}\\\\*[2pt]")
            o_truoc = o
        dau = r"$^\dagger$" if r.nguon.startswith("sample_30") else ""
        cm = ten_emoji(rut_gon_comment(r.comment))
        ghi_rg = f" {{\\color{{xam}}(rút gọn; gốc {r.so_tu} từ)}}" if r.so_tu > 150 else f" {{\\color{{xam}}({r.so_tu} từ)}}"
        cmt = (f"\\leavevmode{{\\color{{xam}}\\itshape Video: {tex(r.video_title_rut_gon)}}}\\newline "
               f"{tex(cm)}{ghi_rg}")
        nx = (f"{tex(r.nhan_xet)}\\newline {{\\color{{xam}}\\footnotesize\\itshape Hiện tượng: {tex(r.hien_tuong)}. "
              f"Độ khó: {r.do_kho}.}}")
        L.append(f"{r.stt} & {r.StereoQueerEval_id[12:]}{dau}\\newline{{\\color{{xam}}\\scriptsize f{r.fold}}} & "
                 f"A: {NHAN_A[r.stereotype]}\\newline B: {NHAN_B[r.hate_speech]} & {cmt} & {nx} \\\\")
        L.append(r"\addlinespace[3pt]")
    L.append(r"\end{longtable}")
    (texdir / "bang_chi_tiet.tex").write_text("\n".join(L) + "\n", encoding="utf-8")

    print(f"Đã ghi {HERE / 'samples_65.csv'} ({n} mẫu, {n30} mẫu từ sample_30_B.csv)")
    print(out.groupby(["stereotype", "hate_speech"]).size().to_string())
    print(out.do_kho.value_counts().to_string())


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--goi-y", action="store_true", help="In ứng viên theo ô và hiện tượng (seed cố định)")
    p.add_argument("-k", type=int, default=8, help="Số ứng viên mỗi bộ lọc ở chế độ gợi ý")
    args = p.parse_args(argv)
    df = doc_du_lieu()
    if args.goi_y:
        goi_y(df, args.k)
    else:
        xuat(df)


if __name__ == "__main__":
    sys.exit(main())
