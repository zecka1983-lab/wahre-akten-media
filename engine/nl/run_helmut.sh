set -e
export HVOICE=g1jpii0iyvtRs8fqXsd1 HSET=0.95,0.5,0.3
VFX="highpass=f=70,equalizer=f=1000:t=q:w=0.8:g=-2,highshelf=f=8000:g=-1.5,bass=g=2:f=100,acompressor=threshold=-22dB:ratio=2.5:attack=6:release=120:makeup=3,aecho=0.8:0.5:45|90:0.12|0.07"
for n in kopf schreck; do
  TDIR=helmut_nl OUTN=${n}H python3 mk_short.py $n
  CLIPS=clips_${n}H SEGS=segs_${n}H.json python3 extract.py timeline_${n}H.json
done
for n in hkblieb hkspuren; do
  TDIR=../hk/helmut_hk SCRIPT=../hk/script.json SPEC=shorts_hk.json OUTN=${n}H python3 mk_short.py $n
  IMGDIR=../hk/img COLOR=1 CLIPS=clips_${n}H SEGS=segs_${n}H.json python3 extract.py timeline_${n}H.json
done
SHORT=1 SEGS=segs_kopfH.json OUT=data_kopfH.js TOP="DER GESTOHLENE KOPF|Der Fluch von Nosferatu" python3 build_data.py timeline_kopfH.json
SHORT=1 SEGS=segs_schreckH.json OUT=data_schreckH.js TOP="ER HIESS WIRKLICH SCHRECK|Der Vampir aus Nosferatu" python3 build_data.py timeline_schreckH.json
SHORT=1 SCRIPT=../hk/script.json SEGS=segs_hkbliebH.json OUT=data_hkbliebH.js TOP="DER MÖRDER BLIEB|Hinterkaifeck · 1922" FOOT="Illustrationen: KI-generiert · nachgestellte Szenen" python3 build_data.py timeline_hkbliebH.json
SHORT=1 SCRIPT=../hk/script.json SEGS=segs_hkspurenH.json OUT=data_hkspurenH.js TOP="SPUREN IM SCHNEE|Hinterkaifeck · 1922" FOOT="Illustrationen: KI-generiert · nachgestellte Szenen" python3 build_data.py timeline_hkspurenH.json
for n in kopfH schreckH hkbliebH hkspurenH; do VFX="$VFX" DUCK=.7 python3 audio_mix_short.py $n; done
echo PREPDONE
