agent(planner; coder; tester; auditor).
clearance(planner, 2). clearance(coder, 1). clearance(tester, 1). clearance(auditor, 3).
task(design, 2). task(build, 1). task(test, 1). task(deploy, 3).

% Each task is done by exactly one agent and reviewed by exactly one agent
1 { does(A, T) : agent(A) } 1 :- task(T, _).
1 { reviews(A, T) : agent(A) } 1 :- task(T, _).

% Hard rules
:- does(A, T), reviews(A, T).                          % no one reviews their own work
:- does(A, T), task(T, N), clearance(A, C), C < N.     % the doer needs the clearance
:- reviews(A, T), task(T, N), clearance(A, C), C < N.  % so does the reviewer
:- agent(A), #count { T : does(A, T) } > 1.            % at most one task each

% Soft goal: spread the reviewing load
load(A, K) :- agent(A), K = #count { T : reviews(A, T) }.
#minimize { K*K, A : load(A, K) }.

#show does/2.
#show reviews/2.
