// Recorded by running the game: [minutes after 08:00, lane] for Lestrade (L) and Straker (S), player only waiting.
const DAY={"normal":{"L":[[2,0],[5,1],[18,2],[76,3],[151,4],[158,5],[160,6],[269,5],[271,7],[368,5],[370,6],[416,5],[418,7]],"S":[[2,4],[157,5],[158,6],[268,5],[270,7],[367,5],[369,6],[415,5],[417,7]],"end":420},"nostraker":{"L":[[2,0],[5,1],[18,2],[76,3],[151,4]],"S":[[2,4]],"end":null},"notrains":{"L":[[2,0],[5,1],[18,2]],"S":[[2,4]],"end":null},"nocabs":{"L":[[2,0]],"S":[[2,4]],"end":null}};
// The 136 bytes that move six London trains and two country trains (from $F21D).
const RAIL=unb64("AowQAwKMAgMCjBQDAowCAQe+3QL/AowaBAKMAgQPAoweBAKMAgUOHfIHvt0C/wKMFQMCjAIDAowRAwKMAgEHvt0E/wKMHwQCjAIBB77dBP8CjBsEAowCAQ5G8ge+3Tz/AowXCgKMBAUCjBYKAowDBQe+3Tz/Aow2CgKMBAUCjDcKAowDBQ548g=="),RAIL_AT=0xF21D;
const TRAINS=[[0xF21D,"A"],[0xF22D,"B"],[0xF23A,"C"],[0xF246,"D"],[0xF25B,"E"],[0xF268,"F"],[0xF278,"G"],[0xF28D,"H"]];
