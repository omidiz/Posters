// Everything the page shows. Add a poster here and it appears on the wall.
// Films: file, name, text. First the ones of the live posters, then the teasers for the hall.
export const shorts = [
  ['wind', 'Wind', 'Washing day goes well for about a second and a half.'],
  ['starlings', 'Starlings', 'Thousands of them, and one falcon. Nobody gets caught.'],
  ['ants', 'Ants', 'Someone drops an ice cream. One ant goes to fetch the others.'],
  ['thunder', 'Thunder', 'Count with it: one, two, three…'],
  ['waggle-dance', 'Waggle dance', 'Directions to a flower. Then the flower moves.'],
  ['long-shadows', 'Long shadows', 'The shortest day of the year, up to noon, seen from straight above.'],
  ['fireflies', 'Fireflies', 'They start out of step. Listen for the moment they agree.'],
  ['yawn', 'Yawn', 'It starts at the back. The boss holds out as long as he can.'],
  ['low-tide', 'Low tide', 'The sea lets go of two words, and an oystercatcher signs them.'],
  ['frost', 'Frost', 'One finger writes, one hand wipes, and someone is home.'],
  ['eclipse', 'Eclipse', 'The birds stop first.'],
  ['lichen', 'Lichen', 'Thirty years in seven seconds. Watch out for the snails.'],
].map(([f, ...words]) => ['happening-anyway/' + f, ...words]);
export const films = [
  ['spiky', 'Spiky', 'A balloon drifts far too close to a cactus.'],
  ['macbeth', 'Macbeth', 'Something wicked this way comes, and it drips.'],
  ['ha-ha', 'Ha ha', 'A banana walks into a hall…'],
  ['low-notes', 'Low notes', 'Low, lower, even lower, lowest. Then the bow comes in.'],
  ['sunny', 'Sunny', 'A sunrise that turns out to be breakfast.'],
  ['look', 'Look', '“Don’t”, it says. You will.'],
  ['loud', 'Loud', 'It opens very quietly. That doesn’t last.'],
  ['knotty', 'Knotty', 'It’s easy. Under, over, under, done!'],
  ['plain-talk', 'Plain talk', 'A wall of jargon meets a microphone and loses.'],
  ['book-fair', 'Book fair', 'One more book on the pile can’t hurt.']];

// file, name, text, place in the colour order, social images (if any)
export const hall = [
  ['01-wax', 'Wax', 'Record fair. Forty crates, two listening decks and a warning to bring a bag.', 5],
  ['02-sardine-supper', 'Sardine supper', 'Grilled over charcoal in the yard, with bread, lemon and one long table.', 9],
  ['03-late-show', 'Late show', 'Two films outdoors, under a full moon.', 12],
  ['04-ripe', 'Ripe', 'Tomato day. Bring one you grew, taste forty you didn’t.', 0],
  ['05-sunny', 'Sunny', 'A big breakfast, from 8 until noon.', 3],
  ['06-spiky', 'Spiky', 'Cactus swap. Bring a cutting, leave with another.', 7],
  ['07-your-move', 'Your move', 'Chess night, with one pawn that stands out.', 13],
  ['08-dance-till-ten', 'Dance till ten', 'An early disco for all ages.', 2],
  ['09-loud-gig', 'Loud', 'Three bands and free earplugs.', 15, 'loud'],
  ['10-low-notes-concert', 'Low notes', 'Four cellos, one evening.', 10, 'low-notes'],
  ['11-macbeth-theatre', 'Macbeth', 'Ninety minutes. No interval, no mercy.', 4, 'macbeth'],
  ['12-ha-ha-comedy', 'Ha ha', 'Six stand-ups, ten minutes each, one gong.', 1, 'ha-ha'],
  ['13-plain-talk-conference', 'Plain talk', 'A two-day conference on saying it clearly.', 11, 'plain-talk'],
  ['14-knotty-conference', 'Knotty', 'Mathematicians, weavers and engineers compare notes.', 6, 'knotty'],
  ['15-look-exhibition', 'Look', 'Forty photographs of one street.', 14, 'look'],
  ['16-book-fair', 'Book fair', 'New, second-hand and handmade.', 8, 'book-fair']];
