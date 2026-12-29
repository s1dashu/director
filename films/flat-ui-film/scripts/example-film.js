// example-film.js — copy to <project>/film.js. Two shots of clips `todo` (820×560) and `comment` (1000×620); 60 frames of a clip are a second.
const LIGHTS=[21,24];
FILM={dur:8,cuts:[
 // words on the left: the window's own left edge stays in the picture, the rest runs off it
 [0,t=>{paper('#edeceb');scene(t,'todo',4+t*70,'L',{lights:LIGHTS,push:{from:.55,to:1.2,scale:2.3,at:[0,372],on:[640,540]}});say(['Write','documents.'],t,'L')}],
 // words below: the whole window stays, the comment lifts off it, then the line it was about
 [4,t=>{paper('#e2dcf3');scene(t,'comment',20+t*52,'B',{lights:LIGHTS,pointer:false,lens:[[.5,706,364,286,152,2],[1.9,56,222,500,222,1.6]]});say('Leave a comment.',t,'B')}]]};
