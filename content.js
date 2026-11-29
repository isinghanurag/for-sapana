// ✏️ Everything you see on the site comes from this file — no need to touch the others.
//
// Quick guide
//  • Dates: "YYYY-MM-DD" (or "YYYY-MM-DDTHH:MM:SS+05:30" for an exact moment).
//  • Media lists accept just a file name: photos are looked up in assets/photos/, videos (.mp4) in assets/videos/.
//    Square photos hang in round frames, 4:5 photos in rectangular ones (tools/add_media.py crops them for you).
//    Need a caption? Use { src: "cute-40.jpg", caption: "Diwali 🪔" } instead of the plain name.
//  • A video's poster image is found automatically as <name>-poster.jpg next to it.
//  • Leave a list empty ([]) and that section — and its menu link — disappears.
//  • After editing, bump ?v= in index.html (or run: python3 tools/bump_version.py) so phones load the new version.

window.SITE = {
  hisName: "Anurag Singh",
  herName: "Sapana Singh",

  // Opening screen shown before the site opens (her tap also starts the music)
  intro: { line: "For", name: "Sapana", hint: "tap to open my heart ♡" },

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
    shayari: { nav: "Shayari",      title: "Shayari For You",   subtitle: "Words I wrote with your name in my heart" },
    letter:  { nav: "Letter" },
    moments: { nav: "Coming Soon",  title: "Our Happy Moments", subtitle: "Memories we are yet to make" },
  },

  specialDates: [
    {
      icon: "💬",
      title: `First Conversation`,
      date: "2026-11-02",
      story: `It all started on Jeevansathi.com. I smartly and politely got your number, and from there our story moved to WhatsApp. Then, on the 2nd day, I didn't text you at all - and that evening my screen blipped with a "disappeared" text from you. That's when I realised you were interested too, and from then on there was no looking back.`
    },
    {
      icon: "❤️",
      title: `My "I Love You"`,
      date: "2026-11-06",
      story: `Just a few days later, you were travelling back home for Deepavali. So much mess had happened, and you poured all your emotions out to me. In the middle of all that, you told me "You love me". I know it wasn't the official one, but from that moment I didn't want to hold back anymore - and from the very next day, I openly accepted that I'm falling for you.`
    },
    {
      icon: "🪔",
      title: `Our First Fight`,
      date: "2026-11-07",
      story: `And then, right the next day, I goofed up. I said something you didn't like, and you just blasted at me. We slept muhh phulake that night. But the next morning was Deepawali, 8th November - your favourite festival - and I couldn't let it be ruined for you. We were both feeling terrible, so I collected all my strength and texted you a long Happy Diwali message. You responded so warmly, and my heart fell for you a little more that day.`
    },
    {
      icon: "💞",
      title: `Your "I Love You" Day`,
      date: "2026-11-25",
      story: `Then came the day that was a roller coaster for you. It started sweet - the pretty dresses of my choice got delivered to you (credit lelu thodi apni pasand ki). But then we had a small argument, you had to travel to Kochi via Bhopal, the train got delayed, and on the way you heard about your Papa's dengue. You were just not happy. I had already planned to do something special for you once you reached Bhopal, and honestly, I was a bit scared because of your mood. But I was like fuck it - I'll do it for her even if she gets mad, and I'll handle it calmly. That one step turned out to be a masterstroke. It was the food you had told me only once that you like, and you loved it. And then you turned to me with "Anurag Singh: I ... Love ... You!"`
    }
  ],

  // Her Cuteness wall (photos and videos, in display order)
  cuteWall: [
    "cute-1.jpg", "cute-2.jpg", "cute-5.jpg", "cute-6.jpg",
    "cute-9.jpg", "cute-10.jpg", "cute-11.jpg", "cute-13.jpg",
    "cute-14.jpg", "cute-15.jpg", "video-1.mp4", "cute-16.jpg",
    "cute-18.jpg", "cute-19.jpg", "video-2.mp4", "cute-22.jpg",
    "cute-23.jpg", "cute-24.jpg", "video-3.mp4", "cute-26.jpg",
    "cute-28.jpg", "cute-29.jpg", "video-4.mp4", "cute-31.jpg",
    "cute-32.jpg", "cute-33.jpg", "cute-34.jpg"
  ],

  // Pictures of your shayaris
  shayaris: [
    "shayari-1.jpg", "shayari-2.jpg", "shayari-3.jpg"
  ],

  // Coming Soon frames — once a moment happens, remove comingSoon and add photo / date / text
  happyMoments: [
    { title: "Our First Date", icon: "🌹", comingSoon: true },
    { title: "Our First Trip", icon: "🏔️", comingSoon: true },
    { title: "Sunset Together", icon: "🌅", comingSoon: true },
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
