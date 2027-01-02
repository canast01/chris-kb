/* Chris KB: better search. hooks/search_trim.py puts this in front of the theme's search worker.
   1. Old product names find the new name. 2. Words like "not" and "my" don't count.
   3. Pages with ALL words come first. Only if there are none, pages with some of them. */
(function () {
  var ALIAS = __ALIAS__;
  var STOP = /^(a|able|about|after|all|almost|also|am|among|an|and|any|are|as|at|be|because|been|but|by|can|can't|cannot|could|did|do|does|doesn't|don't|either|else|ever|every|for|from|get|got|had|has|have|he|her|him|his|how|however|i|if|in|into|is|isn't|it|its|just|least|let|like|likely|may|me|might|most|must|my|need|needed|needs|use|used|using|neither|no|nor|not|of|off|often|on|only|or|other|our|own|please|rather|said|say|says|she|should|since|so|some|than|that|the|their|them|then|there|these|they|this|to|too|us|wants|was|we|were|what|when|where|which|while|who|whom|why|will|with|won't|work|working|works|would|yet|you|your)$/;
  var TROUBLE = /\b(not|no|broken|can't|cannot|won't|doesn't|fails?|failed|failing|error|problem|issue|stuck|slow|lost|down)\b/;
  // Verbs that a page may say in another way: they help, but the page can do without them.
  var SAME = [["expand", "extend", "grow", "increase", "resize", "larger"], ["reset", "change", "set"],
    ["remove", "delete"], ["create", "make", "add"], ["install", "deploy", "setup"], ["fix", "repair", "solve"],
    ["check", "show", "see", "view", "find"], ["restart", "reboot"], ["configure"], ["enable"], ["disable"],
    ["open"], ["start"], ["stop"], ["update", "upgrade"]];
  function verb(w) { return SAME.filter(function (g) { return g.indexOf(w) >= 0; })[0]; }
  function stem(w) {
    if (w.length < 5 || /\d/.test(w)) return w;
    var s = w.replace(/(ating|ation|ations|ions?|ings?|ied|ies|ers?|ed|es|e|y|s)$/, "");
    return s.length >= 4 ? s : w;
  }
  function plan(raw) {
    if (/\b(title|text|tags):/.test(raw)) return null;      // the reader uses search signs
    var q = " " + raw.toLowerCase().replace(/[’‘]/g, "'").replace(/[\s\-_,:;!?=\[\]()\/|<>{}\\`"+*~^&#$%@]+|\.(?!\d)/g, " ").trim() + " ";
    if (!q.trim()) return null;
    ALIAS.forEach(function (a) { q = q.replace(new RegExp(" " + a[0] + " ", "g"), " " + a[1] + " "); });
    var all = q.trim().split(/\s+/), words = all.filter(function (w) { return !STOP.test(w); });
    if (!words.length) words = all;
    words = words.filter(function (w, i) { return words.indexOf(w) === i; });
    var typing = !/\s$/.test(raw), help = TROUBLE.test(raw.toLowerCase()) ? " tags:troubleshooting^0.5" : "";
    var nouns = words.filter(function (w) { return !verb(w); });
    function part(must) {
      return words.map(function (w, i) {
        if (must && nouns.length && verb(w)) return w + "^40 " + verb(w).filter(function (x) { return x !== w; }).map(function (x) { return x + "^20"; }).join(" ");
        var s = stem(w), open = s.length > 3 || (typing && i === words.length - 1 && words.length === 1) || (typing && i === words.length - 1 && w.length > 2);
        return must + s + (open ? "*" : "^1") + " " + w + "^4";
      }).join(" ") + help;
    }
    return { words: words, tries: [part("+"), part("")] };
  }
  var listen = self.addEventListener.bind(self), post = self.postMessage.bind(self), now = null, ask = null;
  self.addEventListener = function (type, fn, opt) {
    if (type !== "message") return listen(type, fn, opt);
    ask = fn;
    return listen(type, function (ev) {
      var m = ev.data;
      now = m && m.type === 2 && typeof m.data === "string" ? plan(m.data) : null;
      return fn(now ? { data: { type: 2, data: now.tries.shift() } } : ev);
    }, opt);
  };
  self.postMessage = function (m) {
    if (now && m && m.type === 3) {
      if (!m.data.items.length && now.tries.length) { ask({ data: { type: 2, data: now.tries.shift() } }); return; }
      m.data.items.forEach(function (group) {
        group.forEach(function (doc) {
          var old = doc.terms || {}, terms = {};
          if (Object.keys(old).length) now.words.forEach(function (w) { terms[w] = !!(old[w] || old[stem(w)]); });
          doc.terms = terms;
        });
      });
    }
    post(m);
  };
})();
