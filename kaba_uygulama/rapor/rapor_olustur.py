"""Proje kökünden python -m kaba_uygulama.rapor.rapor_olustur"""
from pathlib import Path
from datetime import date
import os
D = Path(__file__).resolve().parent
F = D/'sekiller'
F.mkdir(exist_ok=True)
os.environ.setdefault('MPLCONFIGDIR', str(D/'.mpl'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit, ImageReader
from .. import ortak as o, tang_igclufastslam as t, lin_itufastslam as l

# Demo çıktısı: poz ortalaması, standart sapma, LM, süre
data = {
    'Lin': [
        [(.291,.154,.264,6.9),(.224,.093,.221,45.5),(.221,.114,.208,44.1),(.282,.249,.265,48.6),(.265,.251,.245,47.8)],
        [(.487,.217,.467,10.9),(.348,.161,.329,47.2),(.382,.150,.372,48),(.246,.141,.233,51.7),(.180,.106,.165,46.1)]],
    'Tang': [
        [(.291,.154,.264,9),(.224,.093,.221,34.3),(.292,.053,.276,58.8),(.278,.199,.267,72.5)],
        [(.344,.089,.323,10.8),(.287,.134,.261,45),(.099,.015,.083,72),(.149,.061,.136,71.7)]]
}
blue,green,ink,gray='#1f77b4','#23863b','#163047','#476277'
names={'Lin':['FastSLAM 1.0','UFastSLAM','Yalnız FNE','Yalnız AGA','Lin · FNE + AGA'],
       'Tang':['FastSLAM 1.0','UFastSLAM','Yalnız GCL','Tang · GCL + AGA']}
colors={'Lin':['tab:red','tab:orange','#96c9eb','#60a8da',blue],
        'Tang':['tab:red','tab:orange','#79c68b','tab:green']}
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.2,'axes.axisbelow':True})

def save(name):
    plt.tight_layout(pad=.55)
    plt.savefig(F/(name+'.png'),dpi=150)
    plt.close()

def flow(name,labels,color):
    fig,ax=plt.subplots(figsize=(8.8,1))
    ax.axis('off')
    n=len(labels)
    for i,s in enumerate(labels):
        x=i/n
        ax.add_patch(plt.Rectangle((x+.014,.12),1/n-.028,.76,fc=color+'12',ec=color))
        ax.text(x+.5/n,.5,s,ha='center',va='center',fontsize=10)
        if i:
            ax.annotate('',(x+.018,.5),(x-.018,.5),arrowprops=dict(arrowstyle='->',color=ink))
    save(name)

def figures():
    s=np.zeros(3)
    path=[]
    for _ in range(300):
        s=o.motion(s,np.array([1.,.1]))
        path.append(s[:2].copy())
    path=np.array(path)
    lm=np.random.default_rng(100).uniform([-10,-2],[10,22],(15,2))
    fig,ax=plt.subplots(figsize=(6,3.5))
    ax.plot(*path.T,'k',label='Gerçek rota')
    ax.scatter(*lm.T,marker='^',color=gray,label='Landmark')
    ax.scatter(*path[149],color=blue,label='150. adım')
    ax.add_patch(plt.Circle(path[149],o.MAX_RANGE,fill=False,ls='--',color=blue,label='15 m menzil'))
    ax.autoscale_view()
    ax.set_aspect('equal')
    ax.set(xlabel='x (m)',ylabel='y (m)')
    ax.legend(loc='center left',bbox_to_anchor=(1,.5))
    save('saha')
    flow('taban',['FastSLAM 1.0\nHareket','UFastSLAM\nHareket + ölçüm','Lin / Tang\nGürültüye uyarlama'],gray)
    for k,c,g in [('Lin',blue,'UKF'),('Tang',green,'GCL-UKF')]:
        flow(k,['UT hareket\nönseli',g+'\npoz düzelt','Pozu\nörnekle','UKF harita\n+ ağırlık' if k=='Lin' else 'Yeni nokta\nmedyanı*','NIS → FNE\nyeni λ' if k=='Lin' else 'GCL-UKF*\n+ ağırlık','Düşük N_eff\nAGA'],c)
        fig,ax=plt.subplots(figsize=(8,2.24))
        for j,rows in enumerate(data[k]):
            m,d,*_=np.array(rows).T
            ax.bar(np.arange(len(m))+.19*(2*j-1),m,.36,color=colors[k],alpha=.52 if not j else 1,
                   hatch='//' if not j else '',edgecolor='white',yerr=d,capsize=3)
        ax.set_xticks(range(len(m)),names[k])
        ax.set_ylabel('Poz RMSE (m)')
        ax.set_ylim(0,max(max(r[0]+r[1] for r in rows) for rows in data[k])*1.12)
        save(k+'_ablasyon')
    x=np.linspace(0,6,401)
    fig,(a,b)=plt.subplots(2,1,figsize=(8,3.65),sharex=True)
    for y,n in zip([2-x,1-abs(x-2.5)/1.5,(x-2.5)/2],['Normal','Orta','Büyük']):
        a.plot(x,y.clip(0,1),label=n)
    a.legend(ncol=3,loc='lower center',fontsize=8)
    a.set_ylabel('Üyelik')
    b.plot(x,[l.fne(v) for v in x],color=blue,lw=2)
    b.set(xlabel='Ortalama NIS / 2',ylabel='λ')
    save('fne')
    x=np.linspace(-10,10,501)
    G=np.exp(-abs(x/t.BETA)**t.ALPHA)
    fig,(a,b)=plt.subplots(1,2,figsize=(8,2.65))
    a.plot(x,x*x/2,color=gray,label='½e²')
    a.plot(x,1-G,color=green,label='1 − G(e)')
    a.set_yscale('symlog',linthresh=1)
    a.set(ylabel='Kayıp',xlabel='Standartlaştırılmış artık e')
    a.legend(fontsize=8)
    b.semilogy(x,1/(G+1e-6),color=green)
    b.set(ylabel='Varyans çarpanı 1/G',xlabel='Standartlaştırılmış artık e')
    save('kayip')
    r=np.zeros(3)
    mu=np.array([4.8,1.9])
    truth=np.array([5.,2.])
    z=o.h(r,truth)+[3,np.deg2rad(20)]
    args=(mu,np.eye(2)*.16,z,lambda m:o.h(r,m),o.R)
    fig,a=plt.subplots(figsize=(8,3.3))
    for point,label,marker,c in [(truth,'Gerçek','*','k'),(mu,'Önsel','o',gray),
        (o.h_inv(r,z),'Ölçüm','x','tab:red'),(o.ukf_update(*args)[0],'UKF','s',blue),
        (t.gcl_ukf_update(*args)[0],'GCL-UKF','+',green)]:
        a.scatter(*point,label=label,marker=marker,color=c,s=95)
        if label=='Önsel':
            a.collections[-1].set_facecolor('none')
    a.set(xlabel='x (m)',ylabel='y (m)')
    a.legend(loc='center left',bbox_to_anchor=(1,.5))
    save('tek')

for f,file in [('a','arial'),('b','arialbd')]:
    pm.registerFont(TTFont(f,'C:/Windows/Fonts/'+file+'.ttf'))
W,H=A4
X=56
L=W-2*X
pdf=Canvas(str(D/'Lin_Tang_Kaba_Uygulama_Raporu.pdf'),pagesize=A4)
title='Lin 2019 ve Tang 2024 — Kaba Uygulama, Ablasyon ve Karşılaştırma'
pdf.setTitle(title)
pdf.setAuthor('Hilal Nur Turan')
def draw(x,y,s,size=10,font='a',color=ink,right=False):
    pdf.setFillColor(color)
    pdf.setFont(font,size)
    (pdf.drawRightString if right else pdf.drawString)(x,H-y,s)
    for ch in s:
        if ord(ch) not in pm.getFont(font).face.charToGlyph:
            print('Eksik',ch)
def box(y,h,c):
    pdf.setFillColor(c)
    pdf.rect(X,H-y-h,L,h,fill=1,stroke=0)
def page(s,c=blue):
    global y,color
    color=c
    if 'y' in globals():
        print('Alt sınır',y)
        pdf.showPage()
    draw(X,50,'2D SLAM     /     ARAŞTIRMA NOTU',9,'b',color)
    draw(W-X,50,'FASTSLAM     •     SİMÜLASYON',9,'a',gray,True)
    box(59,1,color)
    draw(X,796,'Hilal Nur Turan     /     Kaba uygulama ve ablasyon',9,'a',gray)
    draw(W-X,796,'%02d   /   09'%pdf.getPageNumber(),9,'b',color,True)
    y=75
    p(s,18,'b',ink,10)
def p(s,size=10,font='a',c=ink,gap=5,shade=None):
    global y
    dx=10 if shade else 0
    lines=simpleSplit(s,font,size,L-2*dx)
    if shade:
        box(y,len(lines)*(size+3)+14,shade)
        y+=7
    for line in lines:
        draw(X+dx,y+size,line,size,font,c)
        y+=size+3
    y+=gap+(7 if shade else 0)
def sub(s): p(s,12,'b',color,6)
def note(s): p(s,9,'a',gray,8)
def call(s): p(s,10,'b',ink,9,'#eaf5ed' if color==green else '#edf4fa')
def fig(name,h,caption):
    global y
    im=ImageReader(str((D.parent/'sekiller' if name.endswith('_sonuc') else F)/(name+'.png')))
    a,b=im.getSize()
    w=min(L,h*a/b)
    h=w*b/a
    pdf.drawImage(im,(W-w)/2,H-y-h,w,h,mask='auto')
    y+=h+3
    note(caption)
def table(rows,widths,num=99,size=9,pad=4):
    global y
    for i,row in enumerate(rows):
        cells=[]
        for j,s in enumerate(row):
            f='b' if not i or s.startswith('*') else 'a'
            lines=simpleSplit(s.lstrip('*'),f,size,widths[j]-10)
            for line in lines:
                if pm.stringWidth(line,f,size)>widths[j]-9: print('Taşma',line)
            cells.append((f,lines))
        height=max(len(v) for _,v in cells)*(size+2)+2*pad
        box(y,height,'#e0e5e9' if not i else '#fff4c7' if 'UFastSLAM' in row else '#f2f6f9' if i%2 else '#ffffff')
        x=X
        for j,(f,lines) in enumerate(cells):
            for n,line in enumerate(lines):
                draw(x+(widths[j]-5 if j>=num else 5),y+pad+size+n*(size+2),line,size,f,ink,j>=num)
            x+=widths[j]
        y+=height
    y+=9
def report():
    page('Lin 2019 ve Tang 2024 — Kaba Uygulama, Ablasyon ve Karşılaştırma')
    note(date.today().strftime('%d.%m.%Y')+'     /     Hazırlayan: Hilal Nur Turan')
    sub('1   Özet')
    p('•  Danışmanın istediği gibi, makalelerdeki yöntemleri basit kodla uygulayarak hangi bileşenin hangi koşulda işe yaradığını inceledik.')
    p('•  İki yöntem de UKF kullanan FastSLAM 2.0 üzerine kurulu. Ana referans UFastSLAM. FastSLAM 1.0 projenin mevcut altyapısını temsil ediyor.')
    call('•  Yanlış R altında Lin poz RMSE’sini 0.348 m’den 0.180 m’ye indirdi. Kazancın büyük kısmı AGA’dan geldi. FNE tek başına hatayı artırdı.')
    call('•  %10 aykırı ölçümde Tang hatayı 0.287 m’den 0.149 m’ye indirdi. Medyanlı başlatmayla yalnız GCL daha iyi sonuç verdi (0.099 m). AGA hatayı artırdı.')
    p('•  Gauss modelinin doğru olduğu koşulda tam yöntemlerin ikisi de UFastSLAM’in gerisinde kaldı.')
    p('•  Tang’a medyanlı başlatmayı biz ekledik. Üç tekrar yalnızca bu düzenekteki eğilimi gösteriyor.')
    sub('2   Deney düzeni')
    p('Tablo 1’deki ortak ayarlarla her yönteme aynı gerçek rota, odometri ve ölçüm dizisini verdik.')
    table([['Tablo 1 · Parametre','Değer','Açıklama'],
    ['Zaman ve örneklem','DT = 0.1 s, 300 adım','M = 20 parçacık, 3 tekrar (k = 0, 1, 2)'],
    ['Kontrol','v = 1 m/s, ω = 0.1 rad/s','Sabit komutla dairesel hareket'],
    ['Harita','15 landmark, tohum 100','[−10, 10] × [−2, 22] m, eşleme biliniyor'],
    ['Sensör','z = [menzil, açı]','Menzil < 15 m, gürültü tohumu 1000 + k'],
    ['Süreç Q','diag(0.3 m/s, 5°/s)²','Kontrol girdisine eklenen gürültü'],
    ['Ölçüm R','diag(0.3 m, 3°)²','A koşulunda gerçek ve varsayılan R aynı'],
    ['Lin B · Yanlış R','r_olcek = 2.0','Gerçek kovaryans 2R, filtre tabanı R'],
    ['Tang B · Aykırı','Ölçüm başına %10','Ek sıfır ortalamalı Gauss sıçraması (standart sapmalar 3 m ve 20°)'],
    ['Yeniden örnekleme','N_eff < M/1.5','Sistematik örnekleme veya AGA']], [107,139,237])
    note('Lin ve Tang’ın gösterimini izledik. PythonRobotics’te Q ve R ters adlandırılır.')
    p('Poz RMSE, tüm adımlarda ağırlıklı ortalama konumun gerçek konuma uzaklığının kareli ortalamasının kareköküdür. Yön hatasını içermez. Tablolarda üç koşunun ortalaması ± standart sapması verilir.')
    p('Landmark (LM) RMSE için son adımın en ağır parçacığındaki görülen noktaları gerçek haritayla karşılaştırdık. Eşit ağırlıkta kod ilk parçacığı seçer.')

    page('2   Deney sahası ve ortak girdiler')
    p('Şekil 1’deki çember tek bir andaki görüş alanını gösterir. Robot ilerledikçe menzile giren noktaların kimliği ölçümle birlikte filtreye verilir.')
    fig('saha',185,'Şekil 1. Siyah çizgi gerçek rotayı, üçgenler sabit referans noktalarını gösteriyor.')
    sub('3   Neden üç kademeli karşılaştırma?')
    call('Şekil 2’de ilk ok, ölçümün poz önerisine girmesini ve harita filtresinin değişmesini gösterir. İkinci ok, Lin ve Tang uygulamalarının ek katkısını ölçer.')
    fig('taban',60,'Şekil 2. İki ayrı karşılaştırma, ortak altyapıdan gelen kazancı ayırır.')
    p('FastSLAM 1.0 (fastslam1.py) pozu yalnız hareket modelinden örnekler. Her landmark için 2 × 2 kovaryanslı genişletilmiş Kalman filtresi (EKF) kullanır.')
    p('UFastSLAM (ufastslam.py) önce ölçümlerle poz dağılımını düzeltir. Ardından bu dağılımdan örnek alır ve haritayı da sigma noktaları kullanan Kalman filtresiyle (UKF) günceller.')
    p('Tablo 2’de bir bileşeni kapatarak etkisini sınadık. AGA kapalıyken eşik aşılırsa sistematik yeniden örnekleme çalışır.')
    table([['Tablo 2 · Varyant','Çağrı','Açık bileşenler'],
    ['UFastSLAM','lin_itufastslam.step','fne_acik=False, aga_acik=False'],
    ['Yalnız FNE','lin_itufastslam.step','fne_acik=True, aga_acik=False'],
    ['Yalnız AGA','lin_itufastslam.step','fne_acik=False, aga_acik=True'],
    ['Lin 2019','lin_itufastslam.step','fne_acik=True, aga_acik=True'],
    ['Yalnız GCL','tang_igclufastslam.step','aga_acik=False, medyan açık'],
    ['Tang 2024','tang_igclufastslam.step','aga_acik=True, medyan açık']], [107,147,229])
    call('Tang’ın iki satırı arasındaki fark AGA’yı sınar. UFastSLAM’den yalnız GCL’ye geçerken başlatma da değişir. Bu deney GCL ile medyanın etkilerini ayrı ayrı ölçmez.')

    page('4   Lin 2019  /  ITUFastSLAM')
    note('IEEE TIE 66(5), 3583–3594    •    lin_itufastslam.py')
    sub('4.1   Yanlış gürültü modeli')
    p('Filtre ölçüme gereğinden fazla güvenirse doğru konuma yakın parçacıklar bile düşük ağırlık alabilir. Lin, gürültü tahminini günceller ve parçacık çeşitliliğini korumaya çalışır.')
    p('Tablo 3’teki üç işlem Şekil 3’te bir parçacığın güncelleme sırasına göre gösteriliyor.')
    table([['Tablo 3 · Makalede','Bizim kodda','Fonksiyon'],
    ['ITUKF önem örneklemesi','UT hareket önseli, bilinen her noktayla UKF düzeltmesi. Ölçüm kovaryansı R* + H Σ Hᵀ harita belirsizliğini içerir. Poz N(ŝ, P) dağılımından çekilir.','ut_motion_prior ve ukf_update'],
    ['Bulanık gürültü tahmini (FNE)','Landmark UKF yenilikleri ağırlığı ve bir sonraki adımın λ değerini belirler. Her parçacık kendi λ değerini taşır.','fne'],
    ['Uyarlamalı genetik algoritma (AGA)','Düşük ağırlıklı parçacıklar yüksek ağırlıklı ebeveynle çaprazlanır. Yeni harita güçlü ebeveynden kopyalanır.','aga ve ortak. crossover_mutation']], [114,252,117])
    fig('Lin',59,'Şekil 3. Yeni landmark ilk ölçümle başlar. Yalnız önceden görülen noktalar NIS hesabına girer.')
    sub('4.2   Yenilikten gürültü ölçeğine')
    p('Yenilik ν, ölçüm ile beklenen ölçüm arasındaki farktır. S bunun kovaryansıdır. NIS = νᵀ S^(-1) ν için beklenen değer ölçüm boyutu olan 2’dir. Bu yüzden r = ortalama(NIS) / 2 kullanılır.')
    p('Normal üyelik clip(2 − r, 0, 1), orta üyelik clip(1 − |r − 2.5| / 1.5, 0, 1), büyük üyelik clip((r − 2.5) / 2, 0, 1) olur. Şekil 4’te λ, sırasıyla 0, 0.5 ve 1.5 çıktılarının üyeliklerle ağırlıklı ortalamasıdır.')
    fig('fne',180,'Şekil 4. Üstte üç kuralın etkinliği, altta fne(r) çıktısı. r = 1 yakınında ölçek değişmez.')
    call('Denk. 11   R* = (1 + λ)R ve Q* = (1 + λ)Q. Yanlış R deneyinde sadece ölçüm kovaryansı hatalıyken FNE doğru süreç kovaryansını da büyütür.')
    note('Basitleştirme • Dönüştürülmüş sigma noktaları ve QR tabanlı karekök TUKF yok. Üç kural ve tek adımlık pencere (q = 1) kullanıldı.')

    page('4.3   AGA hangi parçacığı değiştiriyor?')
    p('Ağırlığı en az 1/M olan H parçacıkları korunur. Her düşük ağırlıklı L için bu gruptan rastgele bir H seçilir. Çocuk pozu s_C = 0.3 s_L + 0.7 s_H olur (η = 0.3).')
    p('Mutasyon gerçekleşirse s_M = 2 s_H − s_C olur (Denk. 67). Çocuk, H’nin öteki tarafına aynı uzaklıkta yansır. Sonunda tüm ağırlıklar 1/M yapılır.')
    sub('5   Tang 2024  /  IGCLUFastSLAM')
    note('IJCAS 22(3), 976–988    •    tang_igclufastslam.py')
    p('Aykırı bir menzil veya açı, kare hata kaybını hızla büyütür. Tang’ın genelleştirilmiş korentropi kaybı (GCL) büyük artıkların güncelleme üzerindeki etkisini sınırlar.')
    p('Tablo 4, ölçümün hem poz önerisine hem harita güncellemesine nasıl girdiğini özetliyor.')
    table([['Tablo 4 · Makalede','Bizim kodda','Fonksiyon'],
    ['GCL-UKF','B_R, giriş kovaryansının Cholesky çarpanı. Açı sarıldıktan sonra e = B_R^(-1)(z − h(x)) hesaplanır.','gcl_ukf_update'],
    ['Sabit nokta','G(e) = exp(−|e/β|^α), α = 2, β = 3. Her bileşende G’ye 0.000001 eklenir. En çok 5 tur, durma ölçütü ||Δx|| < 0.0001.','gcl_ukf_update'],
    ['Önem ağırlığı','R* = B_R diag(1/G) B_Rᵀ. Büyüyen S = Pzz + R* kazancı azaltır. Aynı S, Gauss ağırlığında da kullanılır.','step ve gauss'],
    ['AGA','Küme için tek mutasyon olasılığı seçilir.','aga']], [107,264,112])
    p('Şekil 5’te kayıp doygunluğa ulaşırken ölçüm varyansı artar. α = 2 ve β sonsuza giderken G yaklaşık 1 olur ve güncelleme standart UKF’ye yaklaşır.')
    fig('kayip',147,'Şekil 5. Solda kayıplar (1’e kadar doğrusal, sonra logaritmik), sağda etkin varyans çarpanı (logaritmik).')
    sub('5.1   İki AGA kuralının uygulamadaki karşılığı')
    table([['Tablo 5 · Kural','Mutasyon olasılığı p_M  (üst 0.1, alt 0.005)'],
    ['Lin · parçacık','w ≤ w_ort ise 0.1, aksi halde 0.1 − 0.095 (w − w_ort)/(w_max − w_ort). Denk. 64–68.'],
    ['Tang · küme','N_eff < 2M/3 ise 0.1, aksi halde 0.1 − 0.095 (N_eff − 2M/3)/(M/3).']], [111,372])
    call('Tablo 5’te iki kural da bu demoda p_M = 0.1 verir. Lin yalnız w < 1/M olanları mutasyona aday seçer. Tang AGA’yı yalnız N_eff < M/1.5 = 2M/3 iken çağırır.')

    page('5.2   Tek bir aykırı ölçümün etkisi',green)
    p('Şekil 6 için robotu orijine, gerçek noktayı (5, 2) m’ye yerleştirdik. İki filtreye de aynı (4.8, 1.9) m önselini, 0.16 I m² kovaryansını ve gerçek ölçüme 3 m ile 20° ekleyerek oluşturduğumuz z’yi verdik.')
    fig('tek',184,'Şekil 6. Kontrollü örnek. ortak.ukf_update ölçüme doğru kayıyor. gcl_ukf_update önsele çok yakın kaldığından yeşil artı önsel halkasıyla çakışıyor.')
    p('Büyük artığı bastırmak, doğru bir önseli korur. Başlangıç konumu hatalıysa aynı mekanizma sonraki doğru ölçümlerin etkisini de azaltabilir.')
    note('Basitleştirme • Durumun B_P korentropi ağırlıkları 1 alındı. Yalnız ölçüm bileşenleri yeniden ağırlıklandırıldı.')
    sub('5.3   İlk gözlem aykırıysa ne olur?')
    call('Bizim düzeltmemiz  /  Makalede yok\nİlk ölçümden doğrudan nokta üretmek yerine saglam_baslat her parçacıkta üç gözlem biriktirir. Harita noktası üçüncü gözlemde kullanılabilir hale gelir.')
    p('Her gözlem h_inv ile dünya koordinatlarına çevrilir. x ve y için ayrı ayrı medyan alınır (N_BASLAT = 3). Bir uç değer, medyanı diğer iki değerin aralığının dışına çekemez.')
    p('İlk kovaryans 2 H^(-1) R H^(-T) olarak kurulur (BASLAT_KOV = 2). Bedeli, ilk iki gözlemde harita noktasının henüz hazır olmamasıdır.')
    p('Şekil 7’de yeni ve kayıtlı noktalar farklı işlemlerden geçer. Lin’deki FNE adımı burada yoktur.')
    fig('Tang',60,'Şekil 7. Yıldızlı kutular alternatif işlemlerdir. Yeni nokta tamponlanır, kayıtlı nokta GCL-UKF ile güncellenir.')
    sub('5.4   Harita hatası nasıl değişti?')
    p('Aykırı ölçümlerde tam Tang için LM RMSE 0.136 m, yalnız GCL için 0.083 m oldu. Her iki sürüm de medyanlı başlatmayı kullanıyor.')
    call('Eski Tang koşusunda LM RMSE 0.412 m idi (sonuclar.txt). Eski deney 400 adım ve üç yöntem içeriyordu. Değişimin ne kadarını medyanın sağladığını ölçmek için aynı koşullarda başlatmayı açıp kapatmak gerekir.')
    for j,k in enumerate(names):
        scenario=['Yanlış R','%10 aykırı'][j]
        page(['6   Sonuçlar  /  Lin ve yanlış R','6.2   Tang ve aykırı ölçümler'][j],[blue,green][j])
        A,B=data[k]
        gain=lambda m,b:100*(1-m/b)
        call(f'Tablo {6+j}   {scenario} koşulunda {k}, UFastSLAM’e göre poz hatasını %{gain(B[-1][0],B[1][0]):.1f} azalttı. '+['En düşük hata FNE ve AGA birlikteyken elde edildi.','En düşük hata AGA kapalıyken elde edildi.'][j])
        rows=[['Senaryo','Yöntem','Poz RMSE (m)','LM (m)','s/koşu','Kazanç %','Süre ×']]
        for label,block in zip(['A · Gauss','B · '+scenario],[A,B]):
            best=np.min(block,axis=0)
            for name,(m,d,lm,sec) in zip(names[k],block):
                rows.append([label,name,('*' if m==best[0] else '')+f'{m:.3f} ± {d:.3f}',
                    ('*' if lm==best[2] else '')+f'{lm:.3f}',('*' if sec==best[3] else '')+f'{sec:.1f}',
                    ('*' if m==best[0] else '')+f'{gain(m,block[1][0]):+.1f}',('*' if sec==best[3] else '')+f'{sec/block[0][3]:.1f}'])
        table(rows,[77,100,94,52,48,65,47],2,8.7,2.6)
        note('Kazanç = 100 × (1 − poz RMSE / UFastSLAM RMSE). Eksi değer daha yüksek hatayı gösterir. Süre çarpanı FastSLAM 1.0’a göredir. Paralel koşuda (12 mantıksal çekirdek) süreler sistem yüküne duyarlıdır.')
        fig(k.lower()+'_sonuc',[143,165][j],['Şekil 8. Tekrar 0’da ortalama λ, Gauss için 0.04 ve yanlış R için 0.25. R’yi ikiye katlamak için λ = 1 gerekir.','Şekil 10. Tekrar 0’da gerçek rota siyah, FastSLAM 1.0 kırmızı, UFastSLAM turuncu ve Tang yeşil.'][j])
        fig(k+'_ablasyon',109,f'Şekil {9+2*j}. Taralı sol çubuk Gauss, düz sağ çubuk {scenario} koşuludur. Siyah çizgiler ±1 standart sapmayı gösterir.')
        p(f'•  FastSLAM 1.0’dan UFastSLAM’e geçiş A’da %{gain(A[1][0],A[0][0]):.1f}, B’de %{gain(B[1][0],B[0][0]):.1f} kazandırdı. Bu, ortak altyapının katkısıdır.')
        if not j:
            p('•  Şekil 9’da yanlış R altında yalnız FNE hatayı 0.348’den 0.382 m’ye çıkardı. AGA tek başına 0.246 m’ye indirdi. FNE, AGA ile birlikte ek iyileşme sağladı (0.180 m).')
            p('•  Şekil 8’de λ yaklaşık altı katına çıkıyor ama 1’e ulaşmıyor. Olası neden geri besleme. Büyütülen R* yenilik kovaryansını artırınca NIS ve sonraki λ düşebilir. Daha uzun pencere bu dalgalanmayı azaltabilir.')
        else:
            p('•  Şekil 10’da rotalar yakın görünse de Şekil 11’de aykırı ölçümlerde fark açık. Medyanlı GCL 0.099 ± 0.015 m verdi. AGA eklenince hata 0.149 ± 0.061 m’ye çıktı.')
            p('•  Gauss koşulunda Lin (0.265 m) ve Tang (0.278 m) tabanı (0.224 m) geçemedi. Farklar standart sapmalardan küçük. Üç tekrarla istatistiksel üstünlük çıkarılamaz.')
            p('•  AGA’lı koşuların değişkenliği yüksek olabiliyor. Lin’in Gauss koşulunda standart sapma 0.251 m’ye ulaştı.')

    page('7   Sınırlamalar ve sonraki adımlar')
    p('•  Üç eşlenmiş tekrar az. Öncelik, aynı gürültü dizilerini yöntemler arasında paylaşarak 30–50 Monte Carlo tekrarı çalıştırmak ve koşu bazındaki farkları incelemek.')
    p('•  Tam TUKF, kapsamlı FNE kuralları ve B_P ağırlıkları eksik. Önce q > 1 penceresini, ardından yanlış R ve aykırı ölçümlerin birlikte olduğu koşulu sınamak gerekir.')
    p('•  Eşleme biliniyor ve gerçek LiDAR verisi yok. Ana simülatöre entegrasyonda bilinmeyen eşlemeyi ve medyanlı başlatmayı ayrı ayrı sınamak gerekir.')
    sub('Ek A   Danışman görüşmesi için kısa yanıtlar')
    p('Tablo 8, algoritma farklarını ve deneyden çıkarılabilecek sonuçları özetliyor.')
    table([['Tablo 8 · Soru','Kısa yanıt'],
    ['1   FastSLAM 1.0 ve 2.0 nasıl ayrılır?','1.0 hareketten örnekler. Lin ve Tang, 2.0’daki ölçümle düzeltilmiş öneriyi UKF ile kurar.'],
    ['2   Neden UFastSLAM?','Yalnız 1.0’a bakmak, ölçümlü öneri ve UKF kazancını da Lin veya Tang’a yazardı.'],
    ['3   UT neden tercih edilir?','UT, sigma noktalarını doğrusal olmayan modelden geçirir. EKF’nin yerel teğet yaklaşımından daha iyi moment tahminleri verebilir. Üstünlük garanti edilmez.'],
    ['4   NIS neden ikiye bölünür?','Kovaryansla normalize edilmiş yenilik karesidir. Menzil ve açı için beklenen toplam 2, oran 1’dir.'],
    ['5   λ neden Q ve R’yi birlikte değiştirir? Neden 1 olmaz?','Tek ölçek, hatanın kaynağını ayırmaz. R* büyüdükçe NIS azalabilir. λ = 1 yalnız gerçek R’yi eşler, Q’yu gereksiz yere iki katına çıkarır.'],
    ['6   FNE neden yalnız AGA ile yararlı göründü?','Olası açıklama, ek süreç belirsizliğinin tek başına dağılımı genişletmesi ve AGA’nın zayıf pozları güçlü olanlara yaklaştırmasıdır. Nedensellik sınanmadı.'],
    ['7   Korentropi neyi sınırlar?','Büyük artıkta çekirdek küçülür, ölçümün etkisi azalır. α eğrinin biçimini, β baskılamanın ölçeğini belirler.'],
    ['8   AGA nasıl farklı?','Sistematik örnekleme mevcut parçacıkları kopyalar. AGA pozları birleştirir. 2 s_H − s_C, çocuğun H etrafındaki yansımasıdır.'],
    ['9   Tang’da AGA neden zarar vermiş olabilir?','Olası açıklama, GCL aykırı ölçüm etkisini zaten azaltırken çaprazlama ve mutasyonun ek poz hatası üretmesidir.'],
    ['10   Neden üç ölçüm ve medyan?','Üç, tek uç değere karşı çoğunluk sağlayan en küçük tek sayıdır. Ortalama uç değerle sürüklenebilir.'],
    ['11   Gauss koşulunda neden kazanç yok?','Varsayılan gürültü zaten doğru. Ek ölçekleme veya baskılama güvenilir bilgiyi azaltabilir.'],
    ['12   Makale tablolarına denk mi?','Hayır. Senaryo, ölçek ve tekrar sayısı farklı. Yalnız değişimin yönü karşılaştırılabilir.']], [164,319],size=9.4,pad=6)

    page('Ek B   Çalıştırma ve dosya haritası')
    sub('B.1   Proje kökünden çalıştırma')
    p('Komutları sırayla çalıştırın. Her demo kendi koşularını paralel yürütür ve yörünge şekillerini kaba_uygulama/sekiller/ içine kaydeder.')
    call('pip install numpy matplotlib reportlab\npython -m kaba_uygulama.lin_demo\npython -m kaba_uygulama.tang_demo\npython -m kaba_uygulama.rapor.rapor_olustur')
    p('Rapor betiği iki demo PNG’sini okur. Sonuç tablolarını kayıtlı data sözlüğünden, yüzdeleri ve süre oranlarını bu sözlükteki değerlerden üretir. Yeni ölçüm alınırsa sözlük de güncellenmelidir.')
    note('PDF, Windows Arial ve Arial Bold yazı tiplerini kullanır. Ek grafikler rapor/sekiller/ altında 150 dpi olarak üretilir.')
    sub('B.2   Kodda nereden başlamalı?')
    p('Tablo 9’daki dosyalar kaba_uygulama/ altındadır. Aynı ölçüm dizisinin nasıl üretildiğini görmek için ortak.py içindeki simulate fonksiyonundan başlanabilir.')
    table([['Tablo 9 · Dosya','Görev'],
    ['ortak.py','Hareket ve sensör modeli, UT, UKF, parçacıklar, çaprazlama, simülasyon ve RMSE hesabı.'],
    ['fastslam1.py','Hareket önerisi ve landmark EKF güncellemesi.'],
    ['ufastslam.py','Lin adımını FNE ve AGA kapalı çağıran referans.'],
    ['lin_itufastslam.py','Ölçümlü poz önerisi, FNE ve ağırlığa bağlı AGA.'],
    ['tang_igclufastslam.py','GCL-UKF, medyanlı başlatma ve N_eff tabanlı AGA.'],
    ['demo_ortak.py','Paralel koşular, özet tablolar ve yörünge çizimleri.'],
    ['lin_demo.py','Gauss ve yanlış R için beş varyant, λ zaman dizisi.'],
    ['tang_demo.py','Gauss ve aykırı ölçüm için dört varyant.'],
    ['karsilastir.py','Üç yöntemli karşılaştırmayı çalıştırır.'],
    ['README.md ve sonuclar.txt','Deney açıklaması ve önceki 400 adımlık koşunun kaydı.'],
    ['rapor/rapor_olustur.py','Ek şekiller, hesaplanan oranlar ve bu PDF.']], [162,321],size=10,pad=7)
    print('Alt sınır',y)
    pdf.save()

if __name__=='__main__':
    figures()
    report()
