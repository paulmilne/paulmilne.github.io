% The grandfather paradox as an answer set program (run: clingo grandfather.lp 0)
% Uncomment one block at a time.

% 1. A sure shot: no answer set (UNSATISFIABLE)
alive :- not shot.
born  :- alive.
shot  :- born.

% 2. A gun that may jam: exactly one answer set, {jams, alive, born}
% { jams }.
% alive :- not shot.
% born  :- alive.
% shot  :- born, not jams.

% 3. A bootstrap loop: the only answer set is empty; stable models reject self-supporting facts
% knows :- told.
% told  :- knows.

% 4. Interstellar's STAY message: exactly one answer set, {leaves, in_tesseract, sends_stay, receives_stay}.
%    The message is sent and received, and never heeded.
% { heeds }.
% stays         :- receives_stay, heeds.
% leaves        :- not stays.
% in_tesseract  :- leaves.
% sends_stay    :- in_tesseract.
% receives_stay :- sends_stay.
