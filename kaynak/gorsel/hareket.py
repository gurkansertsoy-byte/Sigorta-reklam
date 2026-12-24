# what moves in every photo that is brought to life: plate -> description for the image-to-video model
CAM=" The camera stands still on a tripod and the framing does not change. Realistic documentary footage, natural light, smooth natural motion, faces stay consistent and sharp."
WALK=" The camera moves backwards with them at the same distance. Realistic documentary footage, natural light, smooth natural motion, faces stay consistent and sharp."
M={
'f1_far':"Heavy rain falls on a dark city street in the evening. The white sedan with its headlights on drives steadily towards the camera, its wheels turning and throwing up a fine spray from the wet asphalt. Reflections of the street lamps ripple in the puddles and raindrops splash on the road.",
'f1_berber':"A barber with a grey moustache and a navy apron stands in the doorway of his small shop. He breathes calmly, his smile grows warmer, he gives a small friendly nod and blinks. The leaves of the potted olive tree move gently in the breeze.",
'f1_aile':"A father carries his laughing three-year-old son on his arm and walks towards the camera on a tree-lined pavement, the mother walks close beside them with a paper bag. The boy giggles and bounces, the mother tickles his tummy, both parents look at him and laugh. Their hair and coats move with every step, the trees behind them drift softly.",
'f1_araba':"A woman in a denim jacket stands beside her white car with one arm on its roof. She turns the car key in her hand, breathes in, looks up and smiles warmly, her hair moves in the light breeze. Leaf shadows dance softly over the white car and her jacket.",
'f2_cam':"View from the driver's seat at night in heavy rain. The windscreen wiper sweeps across the glass and pushes the water aside, raindrops run down the windscreen, the brake lights of the grey car directly ahead glow red and the distance to it shrinks quickly as our car brakes hard.",
'f2_cekici':"A man in a dark coat talks on his mobile phone at the roadside in the early morning. He nods, breathes out and smiles with relief while he listens. Behind him the yellow recovery truck slowly pulls the grey car up its lowered ramp, the worker in the orange vest watches it.",
'f3_aile':"A couple in their late forties sit on the veranda of their garden house in the evening. The man says something, the woman laughs and lifts her tea glass to take a sip, he smiles at her. The bulb above them sways slightly and the vine leaves move in the evening breeze.",
'f4_kepenk':"A shopkeeper in a green apron pushes the metal roller shutter of her shop upwards with both hands. The shutter rolls up, golden morning light moves over her face, she breathes out, looks into the shop and smiles with satisfaction.",
'f4_dukkan':"Behind the counter of a small grocery the shopkeeper in the green apron hands a paper bag of apples to an elderly customer with a flat cap. He takes the bag, nods and thanks her, both smile and talk for a moment.",
'f5_muayene':"A female doctor in a white coat gently squeezes the bulb of the blood pressure cuff on a man's arm and looks at the gauge, then she looks at him, nods and smiles. The man relaxes, breathes out and smiles back.",
'f5_erkek':"A man in a dark green sweatshirt catches his breath after a run in the park. His chest rises and falls, he wipes his forehead with the back of his hand, looks into the distance and smiles. Light morning mist drifts between the trees behind him.",
'f5_kadin':"A woman in a mustard raincoat walks towards the camera on a city street, her hair and her bag move with every step, she glances to the side and smiles confidently. A tram and people pass softly blurred behind her.",
'f5_cift':"A married couple in their fifties walk arm in arm along the seaside. He breaks off a piece of the simit and holds it out to her, she takes a bite and both laugh. Her scarf moves in the wind, seagulls fly past and small waves glitter behind them.",
'f5_uc':"Breakfast in a small kitchen: a little girl sits on her father's lap, the mother holds a spoon out to her. The girl opens her mouth, takes the spoon, claps her hands and giggles, the parents look at each other and laugh.",
'f5_dort':"A family of four sit close together on a picnic blanket and play cards. The boy holds up a card and cheers, his sister shakes her head and laughs, the parents burst out laughing. Sunlight flickers through the moving leaves.",
'f5_kontrol':"In a bright hospital corridor a nurse in dark blue scrubs shows a sheet of paper to a woman in a camel cardigan. The woman reads it, breathes out with relief and smiles, her husband behind her squeezes her shoulder and smiles too.",
'f6_kapi':"A man in a dark blue coat, seen from behind, stands in front of a tall panel with many door bells. His raised finger moves hesitantly down along the buttons and stops, he tilts his head, undecided.",
'f7_araba':"Dusk on a city street. A silver small crossover waits at a red traffic light, the red glow shines on its bonnet, blurred cars pass in the background and the shop lights twinkle. The driver's car rocks slightly as the engine idles.",
'f7_telefon':"A man in a checked shirt sits at the kitchen table in the evening and listens on his mobile phone. He nods, his face relaxes into a relieved smile and he writes a short note on the notepad. Steam rises from the tea glass.",
'f8_ucgen':"A man in a yellow reflective vest crouches on the road and sets up a red warning triangle, he pushes its foot down, checks that it stands firmly and looks up along the road. Behind him the orange turn signals of the stopped blue car flash.",
'f8_ara112':"A worried woman in a grey coat speaks urgently into her mobile phone, she looks down the street, raises her free hand and waves for help, then listens and nods. Leaves move in the wind behind her.",
'f8_foto':"Two hands hold a smartphone and take a picture of two damaged cars, the thumb taps the shutter button, the hands move slightly closer to the cars.",
'f8_tutanak':"Seen from above, a hand writes with a blue ballpoint pen on a paper form lying on the bonnet of a car, the pen moves from word to word, the other hand holds the paper down. The edge of the paper flutters slightly in the wind.",
'f8_acente':"A man in a grey hoodie leans on a railing next to a street and talks on his mobile phone. He listens, nods, breathes out with relief and smiles. Blurred traffic passes behind him and the light gets brighter.",
'f9_duzen':"A couple about sixty stand in front of a china cabinet. She hands him a tea glass, he puts it carefully on the shelf, they look at each other and smile. Soft morning light falls through the window.",
'f10_ip':"Tiny white and pale yellow baby clothes on a clothes line sway gently in the breeze, a young woman's hand fastens the last little sock with a peg. Sunlight glows through the fabric.",
'f10_cift':"A young couple sit on the floor behind a half-assembled wooden cot. He turns the screwdriver, she looks at the instruction sheet, shakes her head and laughs, he looks at her and laughs too.",
'f10_hamile':"A pregnant woman in a soft blue dress sits by the window, her hands slowly stroke her round belly, she looks down at it and her smile grows, she breathes calmly. The net curtain moves softly in the light breeze.",
'f10_el':"Close-up of a newborn baby's tiny hand wrapped around its father's finger. The little fingers squeeze gently and relax again, the finger moves slightly, soft morning light.",
'f11_vapur':"A couple stand close together at the railing of a ferry on the Bosphorus. The wind moves her long hair, she rests her head on his shoulder and closes her eyes for a moment, he looks out over the water and breathes in deeply. The water glitters and seagulls fly past in the distance.",
'f11_masa':"A couple sit side by side at a kitchen table with papers in the evening. He squeezes her hand, she looks up at him, takes a deep breath and smiles hopefully, he nods and smiles back.",
'f11_sahil':"A couple, seen from behind, walk hand in hand along a seaside path at sunrise with calm steps, their long shadows move with them, small waves glitter and a ferry glides slowly in the distance.",
'f12_bisiklet':"A father runs bent down beside his little daughter who is learning to ride her red bicycle, one hand on the saddle. The wheels turn, she pedals towards the camera and laughs, he laughs too, their hair moves in the golden evening light.",
'f12_cizgi':"A mother draws a pencil line on the white door frame just above her son's head. The boy stands very straight and giggles, she lowers the pencil, looks at the mark and smiles proudly at him.",
'f12_sofra':"A family sit close together at the dinner table. The father says something and everyone laughs, the grandmother passes the bread to the little girl, the mother strokes the girl's hair. Steam rises from the soup under the warm lamp.",
}
WALKS=('f1_aile','f5_kadin','f5_cift','f12_bisiklet','f11_sahil')
def text(k): return M[k]+(WALK if k in WALKS else CAM)
def write(path='/opt/ad/ltx_list.txt'):
    import os; L=[f'/opt/ad/cond/ltx_{k}.raw\t{text(k)}' for k,v in M.items() if not os.path.exists(f'/opt/ad/cond/ltx_{k}.npy')]; open(path,'w').write('\n'.join(L)+'\n'); return len(L)
def collect():
    import os,numpy as np
    for k in M:
        r=f'/opt/ad/cond/ltx_{k}.raw'
        if os.path.exists(r): a=np.fromfile(r,'f4').reshape(-1,4096); np.save(r[:-4]+'.npy',a.astype('f2')); os.remove(r); print(k,a.shape,'std %.3f'%a.std())
if __name__=='__main__':
    import sys; print(write()) if sys.argv[1]=='write' else collect()
