// Original, generic vehicle silhouettes and original educational descriptions. No third-party images.
const RAW=[
['car','陸','乗用車','Passenger car','人を運ぶための自動車。一般的に車内には座席と荷物を置く空間がある。','A road vehicle designed primarily to carry passengers.','..bbb.../.bwwbb../bbbbbbbb/bbbbbbbb/.oo..oo.'],
['bus','陸','バス','Bus','多数の乗客をまとめて運ぶ道路交通機関。路線バスは決められた停留所に停車する。','Carries many passengers; route buses stop at designated stops.','bbbbbbbbb/bwwwwwwwb/bbbbbbbbb/bbbbbbbbb/.oo...oo.'],
['truck','陸','トラック','Truck','荷物を運ぶ自動車。荷台や荷室の形は運ぶ物に合わせて異なる。','A motor vehicle designed to carry goods.','bbbbbb.../bbbbbbww./bbbbbbbb./bbbbbbbbb/.oo...oo.'],
['fire','陸','消防車','Fire engine','火災現場へ消防隊や消火用の装備を運ぶ。ポンプや水槽を備える車両もある。','Carries firefighters and firefighting equipment.','..rrrr.../rrrrrrww./rrrrrrrr./rrrrrrrrr/.oo...oo.'],
['ambulance','陸','救急車','Ambulance','傷病者を医療機関へ運ぶための車両。車内には救急医療用の装備がある。','Transports patients and carries emergency medical equipment.','...rr.../wwwwww../wrrwwwb./wwwwwwww/.oo..oo.'],
['police','陸','パトカー','Police car','警察の活動に使う自動車。警光灯や無線機を装備することがある。','A road vehicle used for police duties.','...rr.../..bwwb../wwwwwwww/oooooooo/.oo..oo.'],
['excavator','陸','油圧ショベル','Excavator','油圧でアームやバケットを動かし、土砂を掘る建設機械。','Uses a hydraulic arm and bucket to dig earth.','.....yyy/....yy.y/...yy..y/.ywy...y/.yyyy.y./oooooo../oooooo..'],
['bulldozer','陸','ブルドーザー','Bulldozer','車体前方のブレードで土砂を押して整地する建設機械。','Pushes soil with a large front blade.','..yy...../..ywy...y/.yyyy...y/yyyyyyyyy/oooooo.y./oooooo...'],
['tractor','陸','トラクター','Tractor','農具を引いたり動かしたりする農業用の車両。','An agricultural vehicle that pulls or powers implements.','..gg..../..gw..../.gggggg./oggggggg/ooo..oo./ooo.....'],
['bike','陸','自転車','Bicycle','一般的にペダルを踏む力で二つの車輪を回して進む。','Typically propelled by pedals and two wheels.','...b..b./..bbb.b./.b..bbb./ooo.b.oo/ooo...oo'],
['steam','鉄道','蒸気機関車','Steam locomotive','ボイラーで発生させた蒸気の力で車輪を動かす機関車。','A locomotive powered by steam from a boiler.','..o...oo./..o...ow./oooooooo./orrrrrrr./ooooooooo/.oo.oo.oo'],
['train','鉄道','電車','Electric train','電力でモーターを動かして走る鉄道車両。','A railway vehicle propelled by electric motors.','....oo.../bbbbbbbbb/bwwwwwwwb/bbbbbbbbb/bbbbbbbbb/.oo...oo.'],
['fasttrain','鉄道','高速鉄道車両','High-speed train','高速で走るため、空気抵抗を抑えた形状を採用する車両が多い。','Designed for high-speed rail travel, often with streamlined bodies.','bbbbbb.../bwwwwbbb./bbbbbbbbb/wwwwwwwww/.oo...oo.'],
['plane','空','旅客機','Passenger aircraft','空路で多くの乗客を運ぶ飛行機。翼で揚力を得て飛行する。','An aircraft designed to transport passengers.','....b..../b...b..../bbbbbb.../.bbbbbbbb/...bbbb../..bb.....'],
['heli','空','ヘリコプター','Helicopter','回転翼で揚力を生み、垂直に離着陸できる航空機。','A rotorcraft capable of vertical takeoff and landing.','bbbbbbbbb/....o..../..bwb..../.bwwbbbbb/.bbbbbb../..o..o.../.oooooo..'],
['balloon','空','熱気球','Hot air balloon','袋の中の空気を温め、周囲より密度を小さくして浮かぶ。','Floats by heating air inside an envelope.','..rrr../.rryrr./rryyyrr/rryyyrr/.rryrr./..rrr../...o.../..bbb..'],
['ship','海','貨物船','Cargo ship','海上で貨物を運ぶ船。コンテナ船など、荷物に応じた種類がある。','A vessel that carries cargo by sea.','......w../rrrbbbw../rrrbbbw../bbbbbbbbb/.bbbbbbbb/..bbbbbb.'],
['sail','海','ヨット','Sailing yacht','帆に受ける風の力を利用して進む船。','A vessel that uses sails to harness wind.','....w..../...ww..../..www..../.wwww..../wwwww..../bbbbbbbbb/.bbbbbbb.'],
['sub','海','潜水艇','Submersible','水中を移動し、観察や調査などに使われる艇。','A craft designed for underwater travel or research.','....y..../...yyy.../..yyyyy../yyyyyyyyy/yyyyyyyyy/.yyyyyyy.'],
['rocket','宇宙','ロケット','Rocket','噴射した物質の反作用で推進する乗り物。人工衛星や宇宙船の打ち上げにも使われる。','Uses reaction thrust to propel payloads or spacecraft.','...r.../..rrr../..www../..wbw../..www../.rwwwr./rrwwwrr/..ooo..'],
['rover','宇宙','惑星探査車','Planetary rover','月や火星などの表面を移動し、地形や物質を調べる探査車。','A mobile vehicle for exploring planetary surfaces.','....w..../....o..../..yyyyy../yyyyyyyyy/ooooooooo/.oo.oo.oo']
];
const COLORS={b:'#3979be',w:'#d7f1fc',o:'#293b4c',r:'#e95850',y:'#efb63c',g:'#58a76a'};
const VEHICLES=RAW.map(([id,category,ja,en,descJa,descEn,shape])=>({id,category,ja,en,descJa,descEn,shape}));
