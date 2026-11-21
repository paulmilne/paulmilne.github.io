% ---------- the architecture: one version of each component ----------
component(ui;api;db;msg;auth).
version(ui,react;ui,vue).          version(api,java;api,node).
version(db,postgres;db,oracle).    version(msg,kafka;msg,rabbit).
version(auth,keycloak;auth,entra).
1 { use(C,V) : version(C,V) } 1 :- component(C).

% compatibility rules
:- use(api,node), use(db,oracle).          % no supported Oracle driver for the chosen Node stack
:- use(msg,kafka), not use(api,java).      % Kafka Streams library only on the JVM
:- use(auth,entra), use(ui,vue).           % in-house Entra SDK only for React
:- use(db,oracle), not use(auth,entra).    % corporate policy: Oracle estates use Entra ID

% licence cost (k£) and build effort (weeks) for each choice
cost(db,oracle,120). cost(auth,entra,40). cost(msg,kafka,30).
effort(ui,react,4).  effort(ui,vue,3).   effort(api,java,6). effort(api,node,4).
effort(db,postgres,3). effort(db,oracle,2). effort(msg,kafka,3). effort(msg,rabbit,2).
effort(auth,keycloak,4). effort(auth,entra,2).
:- #sum { K,C : use(C,V), cost(C,V,K) } > 100.             % licence budget

% ---------- the delivery plan: work packages on a shared pool of teams ----------
#const t = 2.
teams(t). horizon(0..16).
pkg(C) :- component(C).            pkg(integrate). pkg(e2e).
dur(C,D) :- use(C,V), effort(C,V,D).
dur(integrate,3). dur(e2e,2).
after(integrate,api). after(integrate,db). after(integrate,msg).
after(e2e,integrate). after(e2e,ui). after(e2e,auth).
after(ui,api).                                  % UI is built against the API contract

1 { start(P,T) : horizon(T) } 1 :- pkg(P).
:- after(Q,P), start(P,T1), dur(P,D), start(Q,T2), T2 < T1 + D.
active(P,T) :- start(P,S), dur(P,D), horizon(T), S <= T, T < S + D.
:- horizon(T), teams(N), #count { P : active(P,T) } > N.
finish(F) :- F = #max { S + D : start(P,S), dur(P,D) }.

#minimize { F@2 : finish(F) }.                                  % first: finish as early as possible
#minimize { K@1,C : use(C,V), cost(C,V,K) }.                   % then: spend as little as possible
#show use/2. #show start/2. #show finish/1.
