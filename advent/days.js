// The 24 doors of the advent calendar: day, folder, title and one-line teaser.
export const DAYS = [
  [1, "day-01-grow-a-snowflake", "Grow a Snowflake", "A crystal-growth model you can seed"],
  [2, "day-02-koch-snowflake", "The Koch Snowflake", "Infinite edge, finite area"],
  [3, "day-03-pine-cones", "Pine Cones and Sunflowers", "Why plants count in Fibonacci"],
  [4, "day-04-murmurations", "Murmurations", "Three rules make a flock"],
  [5, "day-05-santas-route", "Santa's Route", "Beat an algorithm round the UK"],
  [6, "day-06-sleigh-speed", "How Fast Is the Sleigh?", "One night, two billion children"],
  [7, "day-07-synchronising-lights", "Synchronising Lights", "Fireflies that agree on a beat"],
  [8, "day-08-life-on-the-tree", "Life on the Tree", "Conway's Game of Life as fairy lights"],
  [9, "day-09-wrapping-paper", "Wrapping Paper That Never Repeats", "Penrose tiles and the hat"],
  [10, "day-10-perfect-bauble", "The Perfect Bauble", "A whole room in a sphere"],
  [11, "day-11-reindeer-patterns", "Reindeer Patterns", "Turing's spots and stripes"],
  [12, "day-12-avalanche", "Avalanche!", "Snow, sand and self-organised criticality"],
  [13, "day-13-cutting-the-cake", "Cutting the Cake Fairly", "I cut, you choose, and beyond"],
  [14, "day-14-secret-santa", "Secret Santa", "Why most draws fail, and 1/e"],
  [15, "day-15-twelve-days", "The Twelve Days of Christmas", "364 gifts in a pyramid"],
  [16, "day-16-foxes-and-rabbits", "Foxes and Rabbits in the Snow", "Predators, prey and cycles"],
  [17, "day-17-frost", "Frost on the Window", "Random walkers that build ferns"],
  [18, "day-18-turkey", "When Is the Turkey Cooked?", "The heat equation at dinner"],
  [19, "day-19-drive-home", "The Drive Home", "Traffic jams from nowhere"],
  [20, "day-20-queues", "The Queue at the Tills", "One line or many?"],
  [21, "day-21-thermostat", "Keeping the House Warm", "Feedback, delay and the homeostat"],
  [22, "day-22-solstice", "Solstice", "The shortest day, wherever you are"],
  [23, "day-23-bells", "Bells", "Change ringing and permutation groups"],
  [24, "day-24-star-of-bethlehem", "The Star of Bethlehem", "Jupiter and Saturn in 7 BC"],
];
export const BONUS = [26, "day-26-boxing-day-agents", "Boxing Day Bonus: The Agent's Advent", "What the calendar teaches about agentic AI"];
// A door opens at midnight UK time on its day in December 2026. Add ?preview to any advent URL to open them all.
export function isOpen(day) {
  try { const q = new URLSearchParams(location.search); if (q.has("preview")) localStorage.setItem("advent-preview", q.get("preview") === "off" ? "" : "1"); if (localStorage.getItem("advent-preview")) return true; } catch (e) {}
  const now = new Date(), open = new Date(Date.UTC(2026, 11, day, 0, 0, 0)); // UK is on GMT in December
  return now >= open;
}
