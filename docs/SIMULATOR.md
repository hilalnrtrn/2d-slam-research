# Robot ve ortam simülatörü

[Robot.move](../simulator/robot.py), sabit v ve omega için tam dairesel yay integrasyonu yapar. omega≈0 için x+=v·dt·cos(theta), y+=v·dt·sin(theta); diğer durumda x+=v/omega·(sin(theta+omega·dt)−sin(theta)), y−=v/omega·(cos(theta+omega·dt)−cos(theta)). Açı[-pi, pi) aralığına sarılır; dt pozitif olmalıdır. Pose immutable dataclass'tır.

[GroundTruth](../simulator/ground_truth.py) analitik beklentiyi ve kayıtları ayırır. Stage 1 düz/dönüş/kare testleri bağımsız analitik son pozla karşılaştırılır. Fiziksel aşamalarda gerçek hareket wheel-ground contact integrasyonundan gelir; shaft sayısı veya command true travel diye kullanılamaz.

[Environment](../simulator/environment.py), finite wall segments ve engeller sağlar. [Environment catalog](../simulator/environment_catalog.py) dünyaları:open_sparse, straight_corridor, narrow_corridor, L_corridor, T_junction, multiple_rooms, cluttered, symmetric, complex_loop.

[Trajectory catalog](../simulator/trajectory_catalog.py) aileleri:straight, spin, circle, square, figure_eight, S_shape, zigzag, corridor_traversal, repeated_turns, long_mixed, return_to_start, revisit, random_walk.

Stage 13 radius0.12 m diskle continuous swept-disc collision certificate kullanır; bu collision-response/dynamics çözümü değildir. Bazı rota varyantlarında dünya uygunluğuna göre radius/side/duration değişir. Temel kontrollü ortam kıyası aynı straight komutlarını kullanır; rota ortalamalarını koşulsuz havuzlamak uygun değildir.

Gerçek dünya/planlanan yol estimator'a verilmez. Başlangıç pozu ve hızı kontrollü prior'dır. Kötü estimator pozu duvar geçebilir; fiziksel GT certificate bu kestirime kısıt koymaz. Kapalı rota gerçek loop-closure detector kanıtı değildir.

![Dokuz dünya ve uygulanabilir GT rotaları](assets/environments.png)

[13 rota](assets/trajectories.png) · [Aşama 13](EXPERIMENTS.md#stage-13) · [Sensörler](SENSORS.md).
