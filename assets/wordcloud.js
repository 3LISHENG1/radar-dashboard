/* ============ radar-dashboard · 零依赖 canvas 词云 ============
 * 用法：window.renderWordCloud(canvasEl, [{text,weight},...], opts)
 * 采用阿基米德螺旋 + AABB 碰撞排布，主词居中、权重越大字越大。
 * 返回 true 表示成功绘制；false 表示应降级到 CSS 标签云。 */
(function () {
  var PALETTE = ['#c4b5fd', '#93c5fd', '#6ee7b7', '#f9a8d4', '#fcd34d',
                 '#67e8f9', '#fca5a5', '#d8b4fe', '#a5b4fc', '#5eead4'];

  function intersects(a, b) {
    return !(a.x + a.w < b.x || b.x + b.w < a.x ||
             a.y + a.h < b.y || b.y + b.h < a.y);
  }

  window.renderWordCloud = function (canvas, words, opts) {
    opts = opts || {};
    if (!canvas || !canvas.getContext || !words || !words.length) return false;
    var ctx = canvas.getContext('2d');
    if (!ctx) return false;

    var wrap = canvas.parentElement || canvas;
    var W = Math.max(240, wrap.clientWidth || 600);
    var H = Math.max(220, wrap.clientHeight || 420);
    var dpr = window.devicePixelRatio || 1;
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    canvas.style.width = W + 'px';
    canvas.style.height = H + 'px';
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);

    var maxWords = opts.maxWords || 64;
    var list = words.slice()
      .filter(function (w) { return w && w.text; })
      .sort(function (a, b) { return (b.weight || 1) - (a.weight || 1); })
      .slice(0, maxWords);

    var weights = list.map(function (w) { return +w.weight || 1; });
    var wMax = Math.max.apply(null, weights);
    var wMin = Math.min.apply(null, weights);
    var fMax = opts.maxFont || Math.max(30, Math.min(W, H) * 0.17);
    var fMin = opts.minFont || 13;

    function fontSize(wt) {
      if (wMax === wMin) return Math.round((fMin + fMax) / 2);
      var t = (wt - wMin) / (wMax - wMin);
      // 幂次让大词更突出
      return Math.round(fMin + Math.pow(t, 0.85) * (fMax - fMin));
    }

    var placed = [];
    var cx = W / 2, cy = H / 2, pad = 4;

    for (var i = 0; i < list.length; i++) {
      var item = list[i];
      var fs = fontSize(+item.weight || 1);
      var color = item.color || PALETTE[i % PALETTE.length];
      var ok = false;

      for (var attempt = 0; attempt < 3 && !ok; attempt++) {
        ctx.font = '700 ' + fs + 'px "PingFang SC","Microsoft YaHei",system-ui,sans-serif';
        var tw = ctx.measureText(item.text).width;
        var th = fs * 1.08;
        var angle0 = Math.random() * Math.PI * 2;
        var step = Math.max(3, fs * 0.16);

        for (var s = 0; s < 2600; s++) {
          var theta = s * 0.16;
          var r = step * theta;
          var ang = theta + angle0;
          var x = cx + r * Math.cos(ang) - tw / 2;
          var y = cy + r * Math.sin(ang) * (H / W) - th / 2;
          if (x < pad || y < pad || x + tw > W - pad || y + th > H - pad) {
            if (r > Math.max(W, H)) break;
            continue;
          }
          var rect = { x: x, y: y, w: tw, h: th, text: item.text };
          var clash = false;
          for (var j = 0; j < placed.length; j++) {
            if (intersects(rect, placed[j])) { clash = true; break; }
          }
          if (!clash) {
            placed.push(rect);
            ctx.textBaseline = 'top';
            ctx.fillStyle = color;
            ctx.font = '700 ' + fs + 'px "PingFang SC","Microsoft YaHei",system-ui,sans-serif';
            // 轻微发光，提升暗底可读性
            ctx.shadowColor = color;
            ctx.shadowBlur = fs > 26 ? 14 : 6;
            ctx.fillText(item.text, x, y);
            ctx.shadowBlur = 0;
            ok = true;
            break;
          }
        }
        if (!ok) fs = Math.round(fs * 0.82); // 放不下就缩小再试
      }
      if (fs < fMin - 2) break; // 实在放不下，收尾
    }
    // 保存命中区域（CSS 像素坐标），供点击穿透使用
    canvas._wordLayout = placed;
    return true;
  };
})();
