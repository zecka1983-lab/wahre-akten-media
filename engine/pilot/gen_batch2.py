import concurrent.futures as cf, os
P=os.path.dirname(os.path.abspath(__file__))
src=open(f'{P}/gen_chars.py').read().split('with cf.ThreadPoolExecutor')[0]
g={'__file__':f'{P}/gen_chars.py'}; exec(src,g)
O=g['OUT'];ST=g['STYLE'];CH=g['CH'];EX=g['EXPR'];run=g['run']
same="The exact same character as in the reference image, same colors, same hat, same outfit details, same round ball shape with no arms and no legs, same art style, but now "
shape="Use exactly the same body shape and art style as the reference image: a single perfectly round ball with no arms, no legs and no feet. A different character: "
rifle="with a long 1850s musket rifle with a bayonet leaning upright against its right side as if held by an invisible hand, the rifle does not cover the face. "
SHIPST="glossy cartoon mobile game sticker art, thick clean dark outline, soft 3D shading, vibrant colors, isolated on a plain pure white background, no water, no shadow, no text"
J1=[
 (f"{shape}{CH['adm']}, {EX['neutral']}. {ST}", f"{O}/adm_neutral.jpg", f"{O}/uk_neutral.jpg", 5),
 (f"{shape}{CH['gov']}, {EX['neutral']}. {ST}", f"{O}/gov_neutral.jpg", f"{O}/uk_neutral.jpg", 5),
 (f"{same}{rifle}{ST}", f"{O}/us_rifle.jpg", f"{O}/us_neutral.jpg", 7),
 (f"{same}{rifle}{ST}", f"{O}/us_rifle_angry.jpg", f"{O}/us_angry.jpg", 7),
 (f"{same}{rifle}{ST}", f"{O}/uk_rifle.jpg", f"{O}/uk_neutral.jpg", 7),
 (f"{same}{rifle}{ST}", f"{O}/uk_rifle_angry.jpg", f"{O}/uk_angry.jpg", 7),
 (f"{same}aiming a long wooden hunting rifle to the right, the rifle floats horizontally at the right side of the ball as if held by an invisible hand, barrel pointing right, clearly visible and not covering the face. {ST}", f"{O}/farmer_aim.jpg", f"{O}/farmer_angry.jpg", 7),
 (f"Same art style as the reference image. A British Royal Navy steam-and-sail warship frigate of the 1850s, side view with the bow pointing left, three masts with white sails AND one black smoke funnel between the masts, dark hull with a yellow stripe and a row of gun ports, red ensign flag at the stern. {SHIPST}", f"{O}/ship.jpg", f"{O}/ship_old.jpg", 7),
 (f"{shape}the ball body is in modern Swiss army green camouflage pattern, wearing a modern green combat helmet, a modern assault rifle leaning at its side, confused worried expression with a sweat drop. {ST}", f"{O}/ch_soldier.jpg", f"{O}/us_neutral.jpg", 7),
 (f"{shape}the ball body is in modern Swiss army green camouflage pattern, wearing a green officer peaked cap with a small white-on-red Swiss cross badge, confident but slightly embarrassed expression. {ST}", f"{O}/ch_captain.jpg", f"{O}/us_neutral.jpg", 7),
 (f"{shape}the ball is painted like the flag of Liechtenstein: upper half royal blue, lower half red, wearing a small golden royal crown on top, sleepy calm expression with half closed eyes. {ST}", f"{O}/li_ball.jpg", f"{O}/us_neutral.jpg", 7),
]
with cf.ThreadPoolExecutor(6) as ex: print(list(ex.map(lambda j: run(j[0],j[1],ref=j[2],seed=j[3]), J1)), flush=True)
J2=[
 (f"{same}{EX['yell']}. {ST}", f"{O}/gov_yell.jpg", f"{O}/gov_neutral.jpg"),
 (f"{same}{EX['smug']}. {ST}", f"{O}/adm_smug.jpg", f"{O}/adm_neutral.jpg"),
 (f"{same}with a huge happy smile, waving cheerfully. {ST}", f"{O}/li_ball_happy.jpg", f"{O}/li_ball.jpg"),
 (f"Same art style and colors as the reference image. An American 1850s side-wheel paddle steamer transport ship, side view with the bow pointing left, two masts and one tall black smoke funnel, large paddle wheel housing on the side, white superstructure, dark hull, United States flag at the stern. {SHIPST}", f"{O}/us_steamer.jpg", f"{O}/ship.jpg"),
]
with cf.ThreadPoolExecutor(4) as ex: print(list(ex.map(lambda j: run(j[0],j[1],ref=j[2],seed=7) if os.path.exists(j[2]) and os.path.getsize(j[2])>0 else None, J2)), flush=True)
for f in os.listdir(O):
    if f.endswith('.jpg') and os.path.getsize(f'{O}/{f}')==0: os.remove(f'{O}/{f}')
print('done')
