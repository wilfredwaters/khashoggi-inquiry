// The tour of the Khashoggi inquiry map: one step per control, in the order a
// reader meets them. Engine: tour.js, the same file in every GIS for Equity app.
// Steps set their own scene through window.APP, so Back and Next work in any order.
(function(){
'use strict';

var STEPS = [
  {at:'#map', say:'The killing of Jamal Khashoggi, step by step, as the UN inquiry and the courts tell it: who flew where, who went into the consulate, and what came after.',
    act:function(){ APP.reset(); }},
  {at:'#card', say:'Each step\'s story, with its sources. Earlier steps stay on the map but fade, so this one stands out.',
    act:function(){ APP.go(19); }},
  {at:'#clock', say:'The date and time of the step being told.'},
  {at:'#play', say:'Play tells the story from the start; the camera follows it.'},
  {at:'#prev', say:'Step back or forward one event at a time.'},
  {at:'#speed', say:'Change the speed: 1, 2, 4 or half speed.'},
  {at:'#chapters', say:'Jump to a chapter: the trap, the visit, the team, the killing, the getaway, the cover-up, and no justice.'},
  {at:'#map', say:'Arrows join companies, governments and rights groups after the killing. Both ends are named. Point at an arrow for what it was.',
    act:function(){ APP.go(51); }},
  {at:'#places', say:'Every place the story has reached. Point at one for its steps; click to keep them and fly there. Here, the consulate.',
    act:function(){ APP.place('consulate'); }},
  {at:'#modes', say:'Story tells it step by step. UN report opens the inquiry\'s own text, paragraph by paragraph.'},
  {at:'#follow', say:'Follow story keeps the camera on each step. Move the map yourself and it lets go; press it to follow again.',
    act:function(){ APP.reset(); }},
  {at:'#nav', say:'Hold to turn, tilt, pan and zoom the camera.'},
  {at:'#side', say:'The legend is also the layer list: switch layers off, or tap a category to hide it.'},
  {at:'#aboutBtn', say:'Where each fact comes from, and every source.'}
];

function start(){ Tour.start(STEPS, {seen:'khashoggi-tour-seen', done:function(){ APP.reset(); }}); }
document.getElementById('tourBtn').addEventListener('click', start);
})();
