/* FpML 5.12 Confirmation View × FX Booking Interactive Quiz Engine
 * Supports:
 *   1. data-quiz-type="choice"  : Multiple-choice scenario / XML review questions
 *   2. data-quiz-type="builder" : Structured XML slot-assembly questions
 */

(function () {
  "use strict";

  function initQuizzes() {
    var cards = Array.prototype.slice.call(document.querySelectorAll(".quiz-card"));
    if (!cards.length) return;

    var scoreEl = document.getElementById("quiz-score-text");
    var resetAllBtn = document.getElementById("quiz-reset-all");
    var state = {};

    function updateScore() {
      if (!scoreEl) return;
      var total = cards.length;
      var answered = 0;
      var correct = 0;
      cards.forEach(function (card, idx) {
        var key = card.getAttribute("data-quiz-id") || ("q" + idx);
        if (state[key] !== undefined) {
          answered += 1;
          if (state[key] === true) correct += 1;
        }
      });
      scoreEl.textContent = "進捗: " + answered + " / " + total + " 問回答済み（正解: " + correct + " / " + total + "）";
    }

    cards.forEach(function (card, idx) {
      var key = card.getAttribute("data-quiz-id") || ("q" + idx);
      var type = card.getAttribute("data-quiz-type") || "choice";
      var feedback = card.querySelector(".quiz-feedback");

      if (type === "choice") {
        var options = Array.prototype.slice.call(card.querySelectorAll(".quiz-option"));
        options.forEach(function (btn) {
          btn.addEventListener("click", function () {
            if (btn.disabled) return;
            var isCorrect = btn.getAttribute("data-correct") === "true";
            var explanation = btn.getAttribute("data-explanation") || "";

            options.forEach(function (opt) {
              opt.disabled = true;
              if (opt === btn) {
                opt.classList.add(isCorrect ? "is-correct" : "is-wrong");
              } else if (!isCorrect && opt.getAttribute("data-correct") === "true") {
                opt.classList.add("is-missed-correct");
              }
            });

            state[key] = isCorrect;
            if (feedback) {
              feedback.className = "quiz-feedback show " + (isCorrect ? "feedback-ok" : "feedback-err");
              var prefix = isCorrect ? "<strong>正解:</strong> " : "<strong>不正解:</strong> ";
              feedback.innerHTML = prefix + explanation;
            }
            updateScore();
          });
        });
      } else if (type === "builder") {
        var selects = Array.prototype.slice.call(card.querySelectorAll(".builder-select"));
        var checkBtn = card.querySelector(".builder-check");
        var resetBtn = card.querySelector(".builder-reset");

        if (checkBtn) {
          checkBtn.addEventListener("click", function () {
            var allFilled = selects.every(function (sel) {
              return sel.value !== "";
            });
            if (!allFilled) {
              if (feedback) {
                feedback.className = "quiz-feedback show feedback-err";
                feedback.innerHTML = "<strong>未選択の項目があります:</strong> すべての空欄を選択してから判定してください。";
              }
              return;
            }

            var wrongSlots = [];
            selects.forEach(function (sel) {
              var expected = sel.getAttribute("data-answer");
              var label = sel.getAttribute("data-slot-label") || "";
              sel.classList.remove("slot-correct", "slot-wrong");
              if (sel.value === expected) {
                sel.classList.add("slot-correct");
              } else {
                sel.classList.add("slot-wrong");
                wrongSlots.push(label + "（正答: <code>" + expected + "</code>）");
              }
            });

            var allCorrect = wrongSlots.length === 0;
            state[key] = allCorrect;

            if (feedback) {
              if (allCorrect) {
                var okMsg = card.getAttribute("data-explanation-correct") || "すべてのスロットを正しい順序と値で組み立てられました。";
                feedback.className = "quiz-feedback show feedback-ok";
                feedback.innerHTML = "<strong>正解:</strong> " + okMsg;
              } else {
                var errMsg = card.getAttribute("data-explanation-incorrect") || "";
                feedback.className = "quiz-feedback show feedback-err";
                feedback.innerHTML =
                  "<strong>一部誤りがあります:</strong> " +
                  wrongSlots.join(" / ") +
                  (errMsg ? "<br>" + errMsg : "");
              }
            }
            updateScore();
          });
        }

        if (resetBtn) {
          resetBtn.addEventListener("click", function () {
            selects.forEach(function (sel) {
              sel.value = "";
              sel.classList.remove("slot-correct", "slot-wrong");
            });
            delete state[key];
            if (feedback) {
              feedback.className = "quiz-feedback";
              feedback.innerHTML = "";
            }
            updateScore();
          });
        }
      }
    });

    if (resetAllBtn) {
      resetAllBtn.addEventListener("click", function () {
        cards.forEach(function (card, idx) {
          var key = card.getAttribute("data-quiz-id") || ("q" + idx);
          delete state[key];
          var feedback = card.querySelector(".quiz-feedback");
          if (feedback) {
            feedback.className = "quiz-feedback";
            feedback.innerHTML = "";
          }
          card.querySelectorAll(".quiz-option").forEach(function (opt) {
            opt.disabled = false;
            opt.classList.remove("is-correct", "is-wrong", "is-missed-correct");
          });
          card.querySelectorAll(".builder-select").forEach(function (sel) {
            sel.value = "";
            sel.classList.remove("slot-correct", "slot-wrong");
          });
        });
        updateScore();
      });
    }

    updateScore();
  }

  /* Optional table filter for reference pages */
  function initTableFilters() {
    var inputs = Array.prototype.slice.call(document.querySelectorAll(".filter-input[data-filter-target]"));
    inputs.forEach(function (input) {
      var targetId = input.getAttribute("data-filter-target");
      var table = document.getElementById(targetId);
      if (!table) return;
      input.addEventListener("input", function () {
        var q = input.value.trim().toLowerCase();
        var rows = table.querySelectorAll("tbody tr");
        rows.forEach(function (row) {
          var text = row.textContent.toLowerCase();
          row.style.display = !q || text.indexOf(q) !== -1 ? "" : "none";
        });
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initQuizzes();
    initTableFilters();
  });
})();
