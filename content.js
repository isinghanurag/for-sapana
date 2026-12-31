// ✏️ Words, music and settings for the site. Photos, videos and special dates live in folders:
//
//  • Special dates   → content/dates/   one .md file per date (copy an existing one)
//  • Her Cuteness    → assets/wall/     drop any photo or video (JPG, PNG, HEIC, MP4, MOV …)
//  • Trips           → assets/trips/our|her|his/<trip-name>/   one folder per trip
//  • Shayari         → assets/shayari/  drop shayari pictures
//
// Push to GitHub and the site rebuilds itself: new files are optimised, cropped, numbered and
// published automatically (see tools/build.py). To preview locally first: python3 tools/build.py
//
// Dates use "YYYY-MM-DD" (or "YYYY-MM-DDTHH:MM:SS+05:30" for an exact moment).

window.SITE = {
  hisName: "Anurag Singh",
  herName: "Sapana Singh",

  // Opening screen shown before the site opens (her tap also starts the music)
  intro: { line: "For", name: "Sapana", hint: "tap to open my heart ♡" },

  // Temporary New Year film shown before the opening screen. Delete this block to take it down.
  newYear: {
    gate: "A little film for you",
    title: "Happy New Year",
    year: "2027",
    name: "Sapana",
    // Plays with the film (YouTube, audio only). Phones need one tap before any sound, hence the play button.
    // start/end in seconds: just the "Happy Ending… sabka bhala ho" part (1:08–1:54), on repeat
    music: { title: "Happy Ending", artist: "Tees Maar Khan · Vishal-Shekhar", youtubeId: "zEFLnqNapkk", start: 68, end: 114 },
    // Each blessing bursts out of its own firework
    blessings: {
      heading: "For You, This Year",
      lines: [
        "May 2027 fill your days with endless smiles",
        "Good health for you and all our loved ones",
        "Success in everything you set your heart on",
        "Lots of travel and beautiful new places to explore",
        "Lots of masti, chapar chapar and bamdassi",
        "And every good thing you do, coming back to you as blessings",
      ],
    },
    // Postcards that fly in (up to 5; the last one lands on top)
    postcards: {
      heading: "My Favourite Views",
      photos: [
        { src: "assets/trips/her/kochi-diaries/0018.jpg", caption: "Kochi sunsets" },
        { src: "assets/trips/her/bhopal-diaries-dec26/0009.jpg", caption: "Bhopal, Dec '26" },
        { src: "assets/wall/0041.jpg", caption: "Lake days" },
        { src: "assets/wall/0028.jpg", caption: "Pure cuteness" },
        { src: "assets/wall/cousins-marriage/0001.jpg", caption: "That smile ♡" },
      ],
    },
    // Wishes, in order — each arrives with a firework
    wishes: {
      heading: "My Wishes for 2027",
      items: [
        { icon: "☕", text: "Finally meeting you" },
        { icon: "🌙", text: "Endless late-night talks and laughs" },
        { icon: "🪔", text: "Celebrating every festival together" },
        { icon: "🙏", text: "Our families meeting each other" },
        { icon: "💍", text: "Marrying you" },
      ],
    },
    love: "I Love You",
    sign: "— Mr. & Mrs. Singh of 2027",
    hint: "tap to begin ♡",
  },

  // Title card on the first page
  hero: {
    greeting: "~ This is for you - Mera Baacha! ~",
    title: "Mr. & Mrs. Singh",
    names: "Sapana & Anurag",
    hashtag: "#SinghSquared",
    tagline: "Like the mountains hold the sky, I'll always hold you.",
    subline: "You are my favourite view",
    button: "Enter Our Story ↓",
  },

  // The counter on the first page counts up from this moment
  togetherSince: "2026-11-01T22:09:00+05:30", // 1 Nov 2026, 10:09 PM IST

  // Background music — audio only (hidden YouTube player). Plays the full song on repeat;
  // add start/end (in seconds) to loop just one part, e.g. start: 30, end: 105
  music: { title: "Aaoge Jab Tum", artist: "Ustad Rashid Khan", youtubeId: "WPwTPhFMm3k" },

  // Section headings and their menu labels (sections appear in the order they're written in index.html)
  sections: {
    dates:   { nav: "Our Dates",    title: "Our Special Dates", subtitle: "The days that changed everything" },
    cute:    { nav: "Her Cuteness", title: "Her Cuteness",      subtitle: "Our little wall of her adorable moods" },
    // Trips: one folder per trip in assets/trips/our|her|his/. "empty" is shown until the first trip is added
    ourTrips: { nav: "Trips", title: "Our Trips", subtitle: "Every road is better with you", empty: { icon: "🧳", text: "Our first trip together is on its way" } },
    herTrips: { title: "Her Trips", subtitle: "Wherever she goes, she takes my heart along" },
    hisTrips: { title: "His Trips", subtitle: "Places I've been, wishing you were there", empty: { icon: "🏔️", text: "Coming Soon" } },
    shayari: { nav: "Shayari",      title: "Shayari For You",   subtitle: "Words I wrote with your name in my heart" },
    letter:  { nav: "Letter" },
    moments: { nav: "Coming Soon",  title: "Our Happy Moments", subtitle: "Memories we are yet to make" },
  },

  // Coming Soon frames — once a moment happens, remove comingSoon and add photo / date / text
  happyMoments: [
    { title: "Our First Meetup", icon: "☕", comingSoon: true },
    { title: "Our First Date", icon: "🌹", comingSoon: true },
    { title: "Our First Kiss", icon: "💋", comingSoon: true },
    { title: "Our First Trip", icon: "🏔️", comingSoon: true },
    { title: "Meeting Our Families", icon: "🙏", comingSoon: true },
    { title: "Proposal Day", icon: "💝", comingSoon: true },
    { title: "Our Engagement", icon: "💍", comingSoon: true },
    { title: "Our Wedding Day", icon: "👰", comingSoon: true },
    { title: "Our Honeymoon", icon: "✈️", comingSoon: true },
    { title: "Our First Diwali Together", icon: "🪔", comingSoon: true },
    { title: "Our First Home", icon: "🏡", comingSoon: true },
    { title: "Our First Baby", icon: "👶", comingSoon: true },
  ],

  letter: {
    heading: "Hello Mera Banachar Baacha",
    body: [
      `I don't know how on earth I fell for you so quickly. You just give me a different kind of peace. The comfort, the empathy, the love, the cuteness, the desire you showed in me - all of it is just blooming inside me.`,
      `And because of that, you keep hovering in my head like a child, and I'm really not able to focus on my stuff. The kid who used to be so indulged in work is actually distracted now - always thinking about you, your cute behaviour, your bamdassi, your gussa, your chapar chapar.`,
      `I have never come across such a sweet, warm personality in my life. I have craved love my entire life, and I think I have finally found someone who is almost on the same level as me. And it's not just how you are with me - your stories about work, and the work you did for needy people, make you stand out from everyone else. Keep doing the good work, and I'm sure it will come back to you in the form of blessings.`,
      `I also know you have had your past, and I'm very much welcoming of it, because it was a part of you once and it's not easy to get over. But I want to make my own space in your world and make you feel the way you always wanted to feel. I want to break all the myths people have told you, or that you have pictured in your head - and it's not me who is doing it, it's God who is showering His blessings on you through me.`,
      `It's been only a few days, but I have actually gone mad for you. You always tell me it's too early to commit or say all these things, but somehow I'm very clear: I want you to be my partner in crime, the Mumma of our kids, my parents' best Bahu - and I'll make sure you see the same efforts from my side for your (our) family.`,
      `I'm actually emotional writing this, but yeah, I wanted to pour all my emotions into it. I'm not sure if you will like it or not, but I want to keep putting in these efforts to make our life the best one, and one to remember.`
    ],
    signOff: "Your Lovely",
    from: "Chu-kundaar"
  },

  footer: "Made with ❤️ among the mountains",
};
