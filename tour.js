/* Guided tour: a progress rail and one "Next" button over the four stops.
   Scrolling is never intercepted. The page scrolls natively; this only reads
   which stop is under the middle of the viewport and offers a shortcut. */
function initTour(root) {
  var scope = root || document;
  var tour = scope.querySelector(".tour");
  if (!tour) return;
  var beats = Array.prototype.slice.call(tour.querySelectorAll(".tour-beat"));
  var end = tour.querySelector(".tour-end");
  if (!beats.length) return;

  var names = beats.map(function (beat) {
    var step = beat.querySelector(".tour-step");
    var text = step ? step.textContent : "";
    return text.split("/").pop().trim();
  });

  var controls = document.createElement("div");
  controls.className = "tour-controls";

  var rail = document.createElement("div");
  rail.className = "tour-rail";
  rail.setAttribute("role", "progressbar");
  rail.setAttribute("aria-label", "Tour progress");
  rail.setAttribute("aria-valuemin", "1");
  rail.setAttribute("aria-valuemax", String(beats.length));
  var fill = document.createElement("span");
  fill.className = "tour-rail-fill";
  rail.appendChild(fill);

  var next = document.createElement("button");
  next.type = "button";
  next.className = "tour-next";

  controls.appendChild(rail);
  controls.appendChild(next);
  tour.appendChild(controls);
  tour.classList.add("tour-ready");

  var current = 0;

  function show(index) {
    current = index;
    rail.setAttribute("aria-valuenow", String(index + 1));
    rail.setAttribute("aria-valuetext", "Stop " + (index + 1) + " of " + beats.length + ": " + names[index]);
    next.textContent = index + 1 < beats.length ? "Next: " + names[index + 1] : "Contact";
    beats.forEach(function (beat, i) {
      if (i === index) beat.setAttribute("data-active", "");
      else beat.removeAttribute("data-active");
    });
  }

  function update() {
    var middle = window.innerHeight / 2;
    var found = -1;
    beats.forEach(function (beat, i) {
      var box = beat.getBoundingClientRect();
      if (box.height > 0 && box.top <= middle && box.bottom > middle) found = i;
    });
    if (found >= 0) {
      show(found);
      controls.setAttribute("data-visible", "");
    } else {
      controls.removeAttribute("data-visible");
    }
  }

  function reduced() {
    return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  }

  next.addEventListener("click", function () {
    var behavior = reduced() ? "auto" : "smooth";
    if (current + 1 < beats.length) {
      beats[current + 1].scrollIntoView({ behavior: behavior, block: "center" });
    } else if (end) {
      end.scrollIntoView({ behavior: behavior, block: "start" });
    }
  });

  show(0);
  update();

  if ("IntersectionObserver" in window) {
    var observer = new IntersectionObserver(update, { rootMargin: "-45% 0px -45% 0px", threshold: [0, 1] });
    beats.forEach(function (beat) { observer.observe(beat); });
    if (end) observer.observe(end);
  } else {
    window.addEventListener("scroll", update, { passive: true });
  }
}

initTour(document);
