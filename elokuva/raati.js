export const meta = {
  name: 'katsojaraati',
  description: 'Blind viewer panel for a YouTube title and thumbnail, or for Shorts: one person, one screen, no hint which video is tested',
  phases: [{ title: 'Raati', detail: 'one agent per person and package' }],
}
// Ohje: elokuva/raati.py. agentType Explore, koska se ei saa projektin ohjeita eika siis tieda, mika videoista on oma.
const IHMISET = {
 "maija": "Maija, 52, teaches Finnish at a school in Jyväskylä, Finland. Sings in a choir, knits, walks in the forest with her dog. In January she saw the Finnish Kullervo feature film at the cinema with a friend. Watches YouTube on her phone in bed for half an hour before sleep. Prefers Finnish but reads English well. Shouting headlines put her off. Tonight she is tired after Christmas week and wants something good.",
 "kenji": "Kenji, 34, office worker in Sapporo, Japan. Plays clarinet in an amateur wind band. Loves Finland: Moomin, saunas, northern lights, and dreams of going there. His English is basic, he skips long English titles. Watches on his phone on the train home, about 25 minutes.",
 "daniel": "Daniel, 27, warehouse worker in Manchester, UK. Plays Elden Ring, God of War and Skyrim. Has game and film scores on while he works, but says classical music is boring stuff for old people. Phone, on the sofa in the evening. Impatient, scrolls fast.",
 "lucia": "Lucía, 22, animation student in Valencia, Spain. Watches an animated short almost every day for inspiration. Sharp eye for stiff anatomy, cheap 3D and AI-generated pictures, and skips those at once. Laptop, late evening.",
 "robert": "Robert, 68, retired teacher in Duluth, Minnesota. All four grandparents came from Finland; he knows a few words and is proud of it. Watches YouTube on the living-room TV with his wife after dinner: nature, history, concerts. Reads the titles before choosing.",
 "helen": "Helen, 61, lives in Edinburgh. Goes to orchestral concerts, sings alto in a choral society, owns several Sibelius recordings. Computer. Cares about what is played and by whom. Distrusts clickbait.",
 "tom": "Tom, 41, Toronto, father of a girl (8) and a boy (11). Friday evening: the family watches something together on the TV before bed, 10-20 minutes, something all three will like. No horror.",
 "amira": "Amira, 19, first-year student in Berlin. Lives alone for the first time and misses home. Loves sad and beautiful things: short films that make her cry, Aurora, Studio Ghibli, winter ambience. Phone, in bed with headphones.",
 "viktor": "Viktor, 45, trombonist in a professional orchestra in Gothenburg, Sweden. Has heard everything. Watches orchestra humour, brass players and cabin videos to switch off. Phone, on the tram after a concert.",
 "sanna": "Sanna, 29, nurse in Oulu, Finland, works shifts. Watches vlogs and true crime, never classical music. Phone, on the sofa after an evening shift. Scrolls fast and stops only if something really grabs her.",
 "aino": "Aino, 37, web designer, a Finn who has lived in Melbourne, Australia, for nine years. Two small children. Misses snow and dark winter evenings. Phone, on the sofa after the children are asleep. YouTube shows her Finnish things because she looks for them.",
 "hiroshi": "Hiroshi, 58, engineer in Tokyo. Plays second violin in an amateur orchestra that has performed several Sibelius works, and has visited Finland twice. Reads English fairly well, prefers Japanese. Phone, Sunday evening.",
 "paolo": "Paolo, 42, pharmacist in Turin, Italy. Loves quiet cinema: Kaurismäki, Wenders, wordless short films. Bored by noise and by adverts. Living-room TV, late evening, after closing the pharmacy.",
 "grace": "Grace, 33, nurse in Vancouver, Canada. Reads Nordic crime novels, saw the animated film Flow three times, cries easily at films. Phone, on the sofa with her cat.",
 "linda": "Linda, 55, bookkeeper in Maine, USA. Knits by the wood stove, likes to have winter on the screen in the evening, loves cabins, snow and old houses. Laptop on the kitchen table.",
 "erik": "Erik, 49, carpenter in Tromsø, Norway. Skis, photographs the northern lights, spends weekends at his cabin. Phone, after dinner.",
 "jonas": "Jonas, 24, engineering student in Trondheim, Norway. Has read The Lord of the Rings and The Silmarillion several times, listens to Howard Shore while studying. Phone, evening.",
 "emily": "Emily, 21, history student in Leeds, UK. Plays Dungeons & Dragons, loves myths and folklore, watches long videos about them. Phone, in bed.",
 "kasia": "Kasia, 35, graphic designer in Kraków, Poland. The Witcher fan since the books, has folk metal and game music on while she works. Laptop, late evening.",
 "ravi": "Ravi, 29, sound editor in Bangalore, India. Makes his own orchestral mock-ups at night, adores film composers, knows little classical music. Phone, after work.",
 "ben": "Ben, 17, high school student in Perth, Australia. Games, fantasy series, plays the cello in the school orchestra because his mother wants it. Phone, fast thumb.",
 "marcus": "Marcus, 24, electrician in Ohio, USA. Shorts on his lunch break: cars, animals, satisfying clips, storms.",
 "priya": "Priya, 31, product manager in Bangalore, India. Travel, nature, calm and satisfying clips before sleep.",
 "jade": "Jade, 16, school student in Lyon, France. Plays the cello in the school orchestra. Fast thumb.",
 "tomas": "Tomás, 38, father of two in Buenos Aires. Watches Shorts on the sofa: football, film scenes, animals."
}
const S = {
  type: 'object',
  properties: {
    first: { type: 'string', enum: ['A','B','C','D','E','F','G','H','none'], description: 'the one you tap first right now' },
    second: { type: 'string', enum: ['A','B','C','D','E','F','G','H','none'], description: 'the one you would also watch tonight' },
    reactions: {
      type: 'array', minItems: 8, maxItems: 8,
      items: { type: 'object', properties: {
        letter: { type: 'string', enum: ['A','B','C','D','E','F','G','H'] },
        i_think_it_is: { type: 'string', description: 'max 14 words: what you believe the video is, from picture and title only' },
        gut: { type: 'string', description: 'max 18 words: your honest gut reaction as this person, what pulled or pushed you' },
        verdict: { type: 'string', enum: ['tap', 'maybe later', 'scroll past'] },
      }, required: ['letter', 'i_think_it_is', 'gut', 'verdict'] },
    },
  },
  required: ['first', 'second', 'reactions'],
}
const S2 = {
  type: 'object',
  properties: {
    shorts: { type: 'array', items: { type: 'object', properties: {
      number: { type: 'integer', minimum: 1 },
      leaves_at: { type: 'number', description: 'the second at which your thumb flicks it away; 99 if you watch it to the end' },
      replay: { type: 'boolean', description: 'would you let it loop at least once more' },
      open_film: { type: 'boolean', description: 'would you tap the small link to the full 14-minute film' },
      what_was_it_about: { type: 'string', description: 'max 24 words, exactly as you would tell a friend afterwards: who, what does he want, what goes wrong. If you did not get it, say honestly that you did not get it' },
      want_to_know: { type: 'string', description: 'max 14 words: the question it left in your head, or "nothing"' },
      why: { type: 'string', description: 'max 22 words, as this person: what kept you or made you leave' },
      weakest: { type: 'string', description: 'max 16 words: the moment, picture or line that felt weak, fake, confusing or dull, with its second' },
    }, required: ['number', 'leaves_at', 'replay', 'open_film', 'what_was_it_about', 'want_to_know', 'why', 'weakest'] } },
  },
  required: ['shorts'],
}
const ketka = args.ketka || Object.keys(IHMISET)
const kysy = (p, label, schema) => agent(p, { label, phase: 'Raati', schema, agentType: 'Explore', model: 'sonnet', effort: 'low' })
phase('Raati')
if (args.laji === 'shorts') {
  const nimet = Object.keys(args.shorts)
  return (await parallel(ketka.map((k, i) => () => {
    const order = nimet.slice(i % nimet.length).concat(nimet.slice(0, i % nimet.length)).slice(0, args.montako || 6)
    const list = order.map((s, j) => `Short ${j + 1}: picture ${args.dir}/${s}.jpg | length ${args.shorts[s][0]} | SOUND: ${args.shorts[s][1]} | CAPTION at the bottom: "${args.shorts[s][2]}"`).join('\n')
    return kysy(`You are going to be one specific person for a few minutes, not an assistant and not an analyst.

WHO YOU ARE: ${IHMISET[k]}

You are in the YouTube Shorts feed on your phone, sound on. Every Short starts by itself; one flick of the thumb and it is gone. On a normal evening you flick away about seven of ten before the second second is over, usually without knowing why. You owe these videos nothing.

Below are the next Shorts in your feed, in this order. For each one you get a picture strip: frames from the video with the time stamp of each frame (the first row is the first 3.3 seconds, the rows below are the rest), and a description of the sound. Open ALL the pictures with the Read tool in one go (parallel calls), then go through them in order as if they were playing. The first frame and the first second decide almost everything.

${list}

For each Short say honestly at which second this person's thumb would flick it away (for example 0.6, 1.4, 3, 8) or 99 if it is watched to the end. Then say what it was about, using only what you saw before you left, and what you would still like to know. Pretty pictures without a point are a "did not get it". Do not be kind. Do not open other files and do not search for anything. Answer only through the structured output.`, k, S2).then(r => ({ k, order, ...r }))
  }))).filter(Boolean)
}
return (await parallel(args.packs.flatMap(pack => ketka.map(k => () => kysy(`You are going to be one specific person for a few minutes, not an assistant and not an analyst.

WHO YOU ARE: ${IHMISET[k]}

Open this picture with the Read tool: ${args.dir}/${pack}/${k}.png
It is a photo of your own screen: what YouTube offers you right now, eight videos marked A-H (letters are only for answering). Look at it the way this person does: a glance at the pictures, then the titles of the few that caught your eye. View counts and channel names are visible to you like to anyone.

Be brutally honest. Real people pass almost everything. You owe none of these a click, and nobody will be hurt. Tap what this person would really tap tonight, not what is worthy, unusual or polite. If two feel equal, take the one your thumb would hit first.

Do not open any other file and do not search for anything. Answer only through the structured output.`, `${pack}:${k}`, S).then(r => ({ pack, k, ...r })))))).filter(Boolean)
