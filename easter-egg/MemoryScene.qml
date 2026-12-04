import QtQuick
// Code-native artwork: two views of the same room, composed in normalized space.
Canvas {
    id: art
    property bool outside: false
    property int chapter: 0
    onOutsideChanged: requestPaint()
    onChapterChanged: requestPaint()
    onWidthChanged: requestPaint()
    onHeightChanged: requestPaint()
    renderStrategy: Canvas.Cooperative
    onPaint: {
        var c = getContext("2d"); c.reset();
        var w = width, h = height;
        function poly(points, color) {
            c.fillStyle=color; c.beginPath();
            c.moveTo(points[0][0]*w, points[0][1]*h);
            for(var i=1;i<points.length;i++) c.lineTo(points[i][0]*w,points[i][1]*h);
            c.closePath(); c.fill();
        }
        function line(x1,y1,x2,y2,color,thick) {
            c.strokeStyle=color; c.lineWidth=thick || 1; c.beginPath();
            c.moveTo(x1*w,y1*h); c.lineTo(x2*w,y2*h); c.stroke();
        }
        var bg = outside ? "#c8c4b6" : "#243940";
        c.fillStyle=bg; c.fillRect(0,0,w,h);
        poly([[0,0],[.5,.34],[.5,.66],[0,1]], outside?"#e7e2d3":"#34515a");
        poly([[1,0],[.5,.34],[.5,.66],[1,1]], outside?"#aaa99e":"#1a2c32");
        poly([[0,1],[.5,.66],[1,1]],outside?"#848e87":"#101719");
        poly([[0,0],[1,0],[.5,.34]],outside?"#d8d4c6":"#17292e");
        // A repeated vanishing point. The architecture is shared; its meaning changes.
        for(var k=0;k<7;k++) {
            var p=k/8, left=p*.45, right=1-left, top=p*.31, bottom=1-p*.31;
            line(left,top,left,bottom,outside?"#929b95":"#53717b",1);
            line(right,top,right,bottom,outside?"#929b95":"#53717b",1);
            line(left,top,right,top,outside?"#b8b8ac":"#4d6870",1);
        }
        for(var q=0;q<6;q++) {
            var t=q/6;
            var y=.04+t*.27, s=.13*(1-t)+.016;
            c.fillStyle=outside?"#f1ecdf":"#b4cdce";
            c.fillRect((.5-s)*w,y*h,s*2*w,Math.max(2,(1-t)*.013*h));
        }
        // Door: the warm side is a clearing; the cold side is a closed aperture.
        c.fillStyle=outside?"#526d64":"#080f12";
        c.fillRect(.452*w,.342*h,.096*w,.322*h);
        c.fillStyle=outside?"#e1c9a0":"#df7868";
        c.fillRect(.489*w,.353*h,.012*w,.302*h);
        if(outside) {
            for(var n=0;n<12;n++) {
                var x=.458+(n*.0073);
                line(x,.35,x+.006,.64,"#9aa88e",1);
            }
        }
        // Shadow stretches into a self that cannot see its source.
        poly([[.50,.68],[.53,.68],[.88,1],[.64,1]],outside?"#52655e":"#080e11");
        // Human figure, deliberately small against the room.
        var fx=.516*w, fy=.51*h;
        c.fillStyle=outside?"#3c4e4a":"#0b1417";
        c.beginPath(); c.arc(fx,fy,10,0,Math.PI*2); c.fill();
        c.fillRect(fx-11,fy+12,22,.105*h);
        line(.511,.63,.505,.69,outside?"#3c4e4a":"#0b1417",5);
        line(.523,.63,.53,.69,outside?"#3c4e4a":"#0b1417",5);
        if(chapter===1) {
            // Water rises in one consciousness; branches reach through the other.
            if(outside) {
                for(var b=0;b<8;b++) {
                    line(.05+b*.047,1,.11+b*.046,.58,"#526d64",3);
                    line(.11+b*.046,.58,.07+b*.046,.43,"#526d64",2);
                }
            } else {
                for(var z=0;z<16;z++) {
                    var yy=.79+z*.014;
                    line(0,yy,1,yy,"#587b83",1);
                }
                poly([[0,.86],[.28,.82],[.46,.88],[.73,.81],[1,.86],[1,1],[0,1]],"#0c191e");
            }
        }
        if(chapter===2) {
            // Two doorways; no instruction about which is the correct life.
            c.fillStyle=outside?"#546d63":"#080f12";
            c.fillRect(.14*w,.30*h,.12*w,.46*h);
            c.fillStyle=outside?"#efd4a4":"#87b7c5";
            c.fillRect(.25*w,.31*h,.008*w,.44*h);
            line(.31,.79,.42,.67,outside?"#6a776b":"#637c82",2);
        }
        // Halftone and sparse plate misregistration. Static: no idle redraw loop.
        c.fillStyle=outside?"#101719":"#c6d5d3";
        c.globalAlpha=outside?.10:.07;
        for(var dx=6;dx<w;dx+=12) for(var dy=6;dy<h;dy+=12) {
            if((dx/w+dy/h)>1.1) { c.beginPath(); c.arc(dx,dy,1,0,6.284); c.fill(); }
        }
        c.globalAlpha=.14;
        for(var stripe=0;stripe<24;stripe++) line(stripe/24,0,0,stripe/24,outside?"#52655e":"#75949b",1);
        c.globalAlpha=1;
    }
}
