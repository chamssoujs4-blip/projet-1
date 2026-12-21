import streamlit as st
import numpy as np
import plotly.graph_objects as go
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from io import BytesIO
import math

st.set_page_config(page_title="Reverse Engineering | Belt & Pulley", page_icon="⚙️", layout="wide")

st.markdown("""
<style>
.stApp {background: radial-gradient(circle at top, #252a2e 0%, #101316 55%, #080a0c 100%); color:#eee;}
section[data-testid="stSidebar"] {background:linear-gradient(180deg,#171b1e,#090b0d); border-right:1px solid #98783d;}
h1,h2,h3 {color:#dfbd70 !important;}
div[data-testid="stMetric"] {background:#1b2024;border:1px solid #8c713e;padding:14px;border-radius:10px;}
.stButton>button {background:linear-gradient(135deg,#80602b,#d7b66b,#76551e);color:#111;border:1px solid #e3c77f;font-weight:bold;border-radius:8px;}
.panel {border:1px solid #9b7b43;border-radius:12px;padding:18px;background:linear-gradient(145deg,#202529,#101316);margin-bottom:12px;}
.small {color:#b9b2a2;font-size:13px;}
</style>
""", unsafe_allow_html=True)

if "unlocked" not in st.session_state: st.session_state.unlocked=False
if "running" not in st.session_state: st.session_state.running=False

def belt_length(d1,d2,c):
    return 2*c + math.pi*(d1+d2)/2 + ((d1-d2)**2)/(4*c) if c>0 else 0

def make_pdf(vals):
    buff=BytesIO()
    c=canvas.Canvas(buff,pagesize=A4)
    w,h=A4
    c.setFillColorRGB(.08,.09,.10); c.rect(0,0,w,h,fill=1,stroke=0)
    c.setFillColorRGB(.85,.72,.43); c.setFont("Helvetica-Bold",18)
    c.drawString(22*mm,h-25*mm,"REVERSE ENGINEERING")
    c.setFont("Helvetica-Bold",13); c.drawString(22*mm,h-34*mm,"OF A BELT AND PULLEY TRANSMISSION")
    c.setStrokeColorRGB(.75,.59,.29); c.line(22*mm,h-40*mm,w-22*mm,h-40*mm)
    c.setFillColorRGB(.92,.92,.90); c.setFont("Helvetica",10)
    y=h-55*mm
    for line in [
        "Rapport technique – EECE 342",
        "",
        f"Diametre poulie motrice D1 : {vals['d1']:.2f} mm",
        f"Diametre poulie receptrice D2 : {vals['d2']:.2f} mm",
        f"Vitesse entree N1 : {vals['n1']:.2f} tr/min",
        f"Distance entre axes C : {vals['c']:.2f} mm",
        f"Rapport ideal D2/D1 : {vals['ratio']:.4f}",
        f"Vitesse sortie ideale N2 : {vals['n2']:.2f} tr/min",
        f"Vitesse lineaire de courroie : {vals['v']:.3f} m/s",
        f"Longueur approximative : {vals['length']:.2f} mm",
        "",
        "Relations utilisees (transmission sans glissement) :",
        "i = D2 / D1 ; N2 = N1 x D1 / D2",
        "v = pi x D1 x N1 / 60 (D1 en metres)",
        "L approx = 2C + pi(D1+D2)/2 + (D1-D2)^2/(4C)",
        "",
        "Remarque : les resultats sont theoriques. Le glissement,",
        "la deformation et les pertes doivent etre mesures pour",
        "obtenir les performances reelles du systeme."
    ]:
        c.drawString(22*mm,y,line); y-=8*mm
    c.save(); buff.seek(0); return buff

if not st.session_state.unlocked:
    st.markdown('<div class="panel" style="text-align:center">',unsafe_allow_html=True)
    st.caption("EECE 342 – CONVERSION D'ÉNERGIE ÉLECTROMÉCANIQUE")
    st.title("REVERSE ENGINEERING")
    st.header("OF A BELT AND PULLEY TRANSMISSION")
    st.markdown("### ⚠️ ATTENTION – SYSTÈME DE TRANSMISSION MÉCANIQUE")
    st.markdown("Tournez le verrou pour accéder au système.")
    st.markdown("## 🔒  VERROUILLÉ")
    st.markdown("### ⚠️ DANGER")
    st.write("Ne pas forcer le mécanisme.")
    if st.button("↻  TOURNER LE VERROU / DÉVERROUILLER",use_container_width=True):
        st.session_state.unlocked=True
        st.rerun()
    st.markdown('</div>',unsafe_allow_html=True)
    st.stop()

st.sidebar.title("⚙️ MENU INDUSTRIEL")
page=st.sidebar.radio("Navigation",["ACCUEIL","MODÉLISATION 3D","DIMENSIONNEMENT","ANALYSE MÉCANIQUE","SIMULATION","COMPOSANTS","RAPPORT PDF"])
if st.sidebar.button("🔒 RETOUR À L'ÉCRAN DE VERROUILLAGE"):
    st.session_state.unlocked=False; st.rerun()

st.caption("EECE 342 – CONVERSION D'ÉNERGIE ÉLECTROMÉCANIQUE")
st.title("REVERSE ENGINEERING OF A BELT AND PULLEY TRANSMISSION")
st.markdown('<div class="small">MECHANICAL TRANSMISSION ANALYSIS · BELT – PULLEYS – SHAFTS – ROTATION</div>',unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### PARAMÈTRES")
    d1=st.number_input("D1 – Poulie motrice (mm)",min_value=10.0,value=120.0,step=5.0)
    d2=st.number_input("D2 – Poulie réceptrice (mm)",min_value=10.0,value=240.0,step=5.0)
    n1=st.number_input("N1 – Vitesse d'entrée (tr/min)",min_value=1.0,value=1500.0,step=50.0)
    center=st.number_input("C – Distance entre axes (mm)",min_value=50.0,value=500.0,step=10.0)
    thickness=st.number_input("Épaisseur courroie (mm)",min_value=0.1,value=5.0,step=0.5)

ratio=d2/d1
n2=n1/ratio
velocity=math.pi*(d1/1000)*n1/60
length=belt_length(d1,d2,center)
omega1=2*math.pi*n1/60
omega2=2*math.pi*n2/60

if page=="ACCUEIL":
    st.markdown('<div class="panel">',unsafe_allow_html=True)
    st.subheader("ÉTAT DU SYSTÈME")
    a,b,c,d=st.columns(4)
    a.success("PWR · ON"); b.success("SÛR · OK"); c.warning("AVERTISSEMENT · PRÊT"); d.error("DÉFAUT · AUCUN")
    st.markdown("### DISJONCTEUR PRINCIPAL")
    x,y,z=st.columns(3)
    x.button("DÉBUT",use_container_width=True)
    y.button("STOP",use_container_width=True)
    z.button("INJECTER",use_container_width=True)
    st.write("Configuration personnalisée : modifiez les paramètres dans le panneau latéral.")
    st.markdown('</div>',unsafe_allow_html=True)
    st.info("Utilisez le menu pour accéder à la modélisation, aux calculs, à l'analyse et au rapport.")

elif page in ["MODÉLISATION 3D","SIMULATION"]:
    st.subheader("MODÈLE CINÉMATIQUE DE TRANSMISSION")
    c1,c2=st.columns([3,1])
    with c1:
        theta=np.linspace(0,2*np.pi,100)
        x1,y1=-center/2,0; x2,y2=center/2,0
        r1=d1/2; r2=d2/2
        fig=go.Figure()
        # belt straight runs and pulley circles
        fig.add_trace(go.Scatter(x=x1+r1*np.cos(theta),y=y1+r1*np.sin(theta),mode="lines",line=dict(color="#d9b45e",width=7),name="Poulie motrice"))
        fig.add_trace(go.Scatter(x=x2+r2*np.cos(theta),y=y2+r2*np.sin(theta),mode="lines",line=dict(color="#aeb6bd",width=7),name="Poulie réceptrice"))
        upper1=y1+r1; upper2=y2+r2; lower1=y1-r1; lower2=y2-r2
        fig.add_trace(go.Scatter(x=[x1,x2],y=[upper1,upper2],mode="lines",line=dict(color="#d4a84d",width=9),name="Courroie"))
        fig.add_trace(go.Scatter(x=[x1,x2],y=[lower1,lower2],mode="lines",line=dict(color="#d4a84d",width=9),showlegend=False))
        fig.add_trace(go.Scatter(x=[x1,x2],y=[0,0],mode="markers",marker=dict(size=10,color="#eeeeee"),name="Arbres"))
        fig.update_layout(template="plotly_dark",paper_bgcolor="#111518",plot_bgcolor="#111518",height=480,margin=dict(l=10,r=10,t=20,b=10),yaxis=dict(scaleanchor="x",scaleratio=1),xaxis_title="Position (mm)",yaxis_title="Position (mm)")
        st.plotly_chart(fig,use_container_width=True)
    with c2:
        st.metric("N1",f"{n1:.0f} rpm")
        st.metric("N2",f"{n2:.1f} rpm")
        st.metric("Rapport i",f"{ratio:.3f}")
        st.metric("Vitesse courroie",f"{velocity:.2f} m/s")
        st.session_state.running=st.toggle("Simulation en marche",value=st.session_state.running)
        st.caption("Visualisation géométrique 2D schématique, non CAO 3D.")

elif page=="DIMENSIONNEMENT":
    st.subheader("DIMENSIONNEMENT ET CALCULS")
    cols=st.columns(4)
    cols[0].metric("Rapport i = D2/D1",f"{ratio:.3f}")
    cols[1].metric("Vitesse sortie N2",f"{n2:.2f} rpm")
    cols[2].metric("Vitesse courroie",f"{velocity:.3f} m/s")
    cols[3].metric("Longueur approx.",f"{length:.1f} mm")
    st.latex(r"i=\\frac{D_2}{D_1},\\qquad N_2=N_1\\frac{D_1}{D_2}")
    st.latex(r"v=\\frac{\\pi D_1 N_1}{60},\\qquad L\\approx 2C+\\frac{\\pi(D_1+D_2)}{2}+\\frac{(D_1-D_2)^2}{4C}")
    st.write(f"Vitesse angulaire entrée : **{omega1:.2f} rad/s**")
    st.write(f"Vitesse angulaire sortie : **{omega2:.2f} rad/s**")
    st.caption("Hypothèse : courroie sans glissement et poulies idéales.")

elif page=="ANALYSE MÉCANIQUE":
    st.subheader("ANALYSE MÉCANIQUE")
    st.markdown('<div class="panel">',unsafe_allow_html=True)
    st.write("La poulie motrice transmet le mouvement à la poulie réceptrice par adhérence entre la courroie et les gorges.")
    st.write("La vitesse périphérique est supposée identique sur les deux poulies en absence de glissement.")
    st.write("Les pertes proviennent principalement de la flexion de la courroie, du frottement et des paliers.")
    st.markdown('</div>',unsafe_allow_html=True)
    st.warning("Les tensions T1/T2, le couple et le rendement nécessitent des données de puissance, de charge ou des mesures expérimentales.")

elif page=="COMPOSANTS":
    st.subheader("IDENTIFICATION DES COMPOSANTS")
    items=[("Courroie","Transmet le mouvement et l'effort tangentiel."),("Poulie motrice","Reçoit le mouvement du moteur."),("Poulie réceptrice","Entraînée par la courroie."),("Arbres","Supportent et transmettent le couple."),("Roulements","Assurent le guidage en rotation."),("Clavettes","Solidarisent poulie et arbre."),("Visserie","Assure l'assemblage mécanique.")]
    for name,desc in items:
        with st.expander(name): st.write(desc)

elif page=="RAPPORT PDF":
    st.subheader("EXPORTER LE RAPPORT TECHNIQUE")
    vals=dict(d1=d1,d2=d2,n1=n1,c=center,ratio=ratio,n2=n2,v=velocity,length=length)
    st.write("Le rapport contient les paramètres saisis, les résultats et les relations théoriques.")
    st.download_button("📄 TÉLÉCHARGER LE RAPPORT PDF",data=make_pdf(vals),file_name="Rapport_Reverse_Engineering_Belt_Pulley.pdf",mime="application/pdf",use_container_width=True)

st.markdown("---")
st.caption("Projet pédagogique – Les valeurs affichées sont calculées à partir des paramètres saisis. Vérifier les mesures réelles avant toute validation.")
