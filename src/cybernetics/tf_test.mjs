import { margins, simulate } from "../../explainers/transfer-functions-and-stability/tf.js";
for (const [K, Ki, tau] of [[1,0,0.3],[3,0,0.3],[5.7,0,0.3],[5.8,0,0.3],[6,0,0.3],[2,1,0],[2,1,0.3],[2.2,0,1]]) {
  const m = margins(K, Ki, tau), ys = simulate(K, Ki, tau, 60); const tail = ys.slice(-200).map(v => v[1]);
  console.log(K, Ki, tau, 'GM', m.gm.toFixed(3), 'PM', m.pm && m.pm.toFixed(1), 'tail range', (Math.max(...tail) - Math.min(...tail)).toFixed(4), 'final', tail[tail.length-1].toFixed(3));
}
