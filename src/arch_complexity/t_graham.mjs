import { listSchedule, bestOrder } from "../../complexity/architecture-np-hard/graham.js";
const D=[3,2,2,2,4,4,4,4,9], E=[[1,9],[4,5],[4,6],[4,7],[4,8]], o=[1,2,3,4,5,6,7,8,9];
console.log(listSchedule(D,E,3,o).makespan, listSchedule(D,E,4,o).makespan, listSchedule(D.map(d=>d-1),E,3,o).makespan, listSchedule(D,E.filter(e=>!(e[0]==4&&(e[1]==5||e[1]==6))),3,o).makespan);
for (const m of [3,4]) { const t=Date.now(), b=bestOrder(D,E,m); console.log(m, b.makespan, b.lb, b.tried, Date.now()-t,'ms'); }
const t=Date.now(), b=bestOrder(D.map(d=>d-1),E,3); console.log('short', b.makespan, b.lb, b.tried, Date.now()-t);
const b2=bestOrder(D,E,1); console.log('1 team', b2.makespan, b2.tried);
