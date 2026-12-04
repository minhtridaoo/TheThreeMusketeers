# Pipeline CS221 / StereoQueerEval — vị trí hiện tại (tối 04/12/2026)

```mermaid
flowchart TD
    classDef done fill:#d8f0dc,stroke:#2e7d32,color:#1b3d1f
    classDef now fill:#ffe0b2,stroke:#e65100,stroke-width:3px,color:#4a2000
    classDef todo fill:#eeeeee,stroke:#9e9e9e,color:#424242
    classDef late fill:#ffcdd2,stroke:#c62828,stroke-width:2px,color:#5c0000

    subgraph G1["Giai đoạn 1 – Thí nghiệm (11–14/10)"]
        D["01: audit, EDA, 5 fold theo video<br/>2.989 mẫu EN"] --> B["02: TF-IDF / baseline"]
        D --> T["03: RoBERTa comment"]
        T --> C["04: context + encoder"]
        C --> M["05: multi-task / class weight / bias"]
        D --> L["06: Qwen zero/few-shot (fold 0)"]
    end

    subgraph G2["Giai đoạn 2 – Làm sạch và chọn hệ thống (18–20/10)"]
        V["P0/P1: kiểm tra OOF, sửa bảng"] --> X["P2 / 07: đọc lỗi 30/30"]
        V --> S["P3 / 08: chọn recipe từ OOF"]
        S --> F["P4: checkpoint final, Kaggle T4"]
    end

    subgraph G3["Giai đoạn 3 – Nâng cấp cho vòng test (26–27/10)"]
        P7["P7: DeBERTa 5 fold<br/>A 0,740 / B 0,604"] --> S2["Chạy lại P3<br/>B = top-3+bias 0,616"]
        S2 --> P8["P8: stack_A 0,759 → nhận"]
        P8 --> P82a["P8.2a: recipe A = stacking"]
        P82a --> P6["P6.1 predict_test.py<br/>P6.2 testtime.py"]
        P6 --> R1["Diễn tập 1 (Kaggle, 164 phút)<br/>A 0,746 / B 0,637"]
        R1 --> V2["Sửa v2: áp stacker/bias theo fold<br/>bundle sqe_p82_v2"]
    end

    B --> V
    M --> V
    L -.->|"bảng đối chiếu riêng"| X
    F --> P7
    V2 --> R2["Diễn tập 2 (v2) – 04/12<br/>A 0,7474 / B 0,6317"]
    R2 --> QD["P8.2c: quy tắc đặt trước<br/>giữ stacking A, giữ bias B"]
    QD --> FZ["Recipe ĐÃ ĐÓNG BĂNG 04/12"]
    FZ --> TS["10/01/2027: BTC phát test<br/>chạy P6.2 trên Kaggle → predict_test.py"]
    FZ --> CK["Xem starting kit Codabench<br/>nhãn B, header, số lượt nộp"]
    CK --> TS
    TS --> NP["Nộp A/B lên Codabench ≤ 31/01/2027"]
    NP --> SP["System paper 02/2027"]

    X --> P5["⭐ BẠN ĐANG Ở ĐÂY<br/>P5: hoàn thiện báo cáo môn CS221<br/>đã có nháp, mục 7.3 đã điền"]
    S --> P5
    FZ --> P5

    class D,B,T,C,M,L,V,X,S,F,P7,S2,P8,P82a,P6,R1,V2,R2,QD,FZ done
    class P5 now
    class CK,TS,NP,SP todo
```
