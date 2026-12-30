---
name: Baard Kolstad
description: Whole sections in one flat colour, one tall plain typeface, and a drummer with the lights left on.
colors:
  night: "#0b0f12"
  snow: "#f5f9fb"
  ember: "#ff6a2b"
  tube: "#a3d5ff"
  magenta: "#ff52b9"
  maple: "#dba468"
typography:
  display:
    fontFamily: "League Gothic, sans-serif"
    fontSize: "22.4cqi"
    fontWeight: 400
    lineHeight: 0.8
  heading:
    fontFamily: "League Gothic, sans-serif"
    fontSize: "clamp(3.25rem, 1.9rem + 5.8vw, 7rem)"
    fontWeight: 400
    lineHeight: 0.9
  date:
    fontFamily: "League Gothic, sans-serif"
    fontSize: "clamp(2.5rem, 1.7rem + 2.8vw, 4.25rem)"
    fontWeight: 400
    lineHeight: 0.86
  lead:
    fontFamily: "Schibsted Grotesk, system-ui, sans-serif"
    fontSize: "clamp(1.25rem, 1.05rem + 0.8vw, 1.625rem)"
    fontWeight: 400
    lineHeight: 1.35
  body:
    fontFamily: "Schibsted Grotesk, system-ui, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 400
    lineHeight: 1.55
  button:
    fontFamily: "Schibsted Grotesk, system-ui, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 750
    lineHeight: 1.2
  small:
    fontFamily: "Schibsted Grotesk, system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.35
spacing:
  shell-inline: "clamp(20px, 4vw, 48px)"
  field-block: "clamp(64px, 9vw, 128px)"
components:
  button-ember:
    backgroundColor: "{colors.ember}"
    textColor: "{colors.night}"
    typography: "{typography.button}"
    padding: "12px 28px"
    height: "56px"
  button-ember-hover:
    backgroundColor: "{colors.snow}"
    textColor: "{colors.night}"
  button-night:
    backgroundColor: "{colors.night}"
    textColor: "{colors.snow}"
    typography: "{typography.button}"
    padding: "12px 28px"
    height: "56px"
  button-night-hover:
    backgroundColor: "{colors.snow}"
    textColor: "{colors.night}"
  button-outline:
    textColor: "{colors.night}"
    typography: "{typography.button}"
    padding: "12px 28px"
    height: "56px"
  button-outline-hover:
    backgroundColor: "{colors.night}"
    textColor: "{colors.snow}"
  show-row:
    backgroundColor: "{colors.ember}"
    textColor: "{colors.night}"
  show-row-hover:
    backgroundColor: "{colors.ember}"
    textColor: "{colors.night}"
---

# Design System: Baard Kolstad

## Overview

**Creative North Star: "House Lights On"**

This is the familiar band-site layout, played by one particular drummer. It opens on a full-width photo, a huge name and a tour button, because fans already know how to use that. The character comes from what follows: whole sections in flat ember orange, light-tube blue and magenta, colours found in his photo and on his record covers.

The lettering is tall, plain and uppercase. Size gives it force, not effects. The copy does the joking, so the design keeps a straight face: "Coming to hit things near you." is set exactly like a serious headline. When being loud and being easy to use pull apart, easy to use wins.

The site is about the drummer, not one of his bands, so each band has its own colour on the records and no band's look sets the tone. It rejects the standard metal page: black and white anonymity, blackletter, skulls, blood red and grunge.

**Key Characteristics:**

- Full-width sections, each a flat field of one colour
- One tall uppercase typeface for the name, headings and dates; one grotesk for reading
- Square corners, solid buttons, 2px rules, no shadows
- Photos and covers in their natural colour
- Dry, deadpan headings with nothing above them
- One entrance: his name rises once on load

## Colors

A cool near-black and near-white, broken up by three saturated colours used at full strength over whole sections.

### Primary

- **Ember** (#ff6a2b): the shows colour. It fills the tour section, the past shows page and the 404 page. On night it marks the main action ("Tour dates", "Play"), the current menu item, a highlighted drum and Leprous on the records.

### Secondary

- **Light-Tube Blue** (#a3d5ff): fills the bio. It also marks cymbals in the parts list and Borknagar on the records.

### Tertiary

- **Magenta** (#ff52b9): fills the clinic, contact and footer section that ends every page. It also marks Rendezvous Point on the records.
- **Maple** (#dba468): the rules in the drum parts list and the bar under ICS Vortex in the hero. It is a material colour, not a section colour.

### Neutral

- **Studio Night** (#0b0f12): the page background, the header, the watch, records and gear sections, all text on a coloured field, and solid buttons on colour.
- **Snow** (#f5f9fb): text on night, snare drums in the parts list, and the hover fill for solid buttons. It is also the colour for any band without its own.

### Named Rules

**The Whole Field Rule.** Colour covers a full-width section edge to edge, or it marks one specific thing. No gradients, tints or coloured cards inside a section. The only gradient is the shade under the hero text.

**The Night on Colour Rule.** Text on ember, blue, magenta or maple is always night. Snow on ember or magenta is below 3:1 and fails.

**The Every Band Its Own Colour Rule.** On the records, the band colour sets the band line, the bar under the tile and the hover fill. A new band gets its own colour or snow, never another band's. Albums run by release date, newest first.

## Typography

**Display Font:** League Gothic (with sans-serif), weight 400, always uppercase
**Body Font:** Schibsted Grotesk (with system-ui, sans-serif), weights 400 to 900

**Character:** League Gothic is tall, narrow and plain, so a few words fill a wide space without any tricks. Schibsted Grotesk is a sturdy news face that stays easy to read on saturated colour.

Both fonts come through Astro's Fonts API: declared in `astro.config.mjs`, loaded with `<Font>` in `src/layouts/Layout.astro`, and mapped to `font-display` and `font-sans` in `src/styles/global.css`.

### Hierarchy

- **Display** (400, 22.4cqi, 0.8): his name in the hero, sized to its container so it fills the width on one line. On screens up to 640px it breaks into two lines at 41cqi.
- **Heading** (400, clamp(3.25rem, 1.9rem + 5.8vw, 7rem), 0.9): one per section, and the page title on inner pages. Balanced line breaks.
- **Date** (400, clamp(2.5rem, 1.7rem + 2.8vw, 4.25rem), 0.86): the day in a show row. The same face sets the menu links on phones, the name in the header, the band names in the hero and the "700+" figure, which is no larger than a heading.
- **Lead** (400 to 700, clamp(1.25rem, 1.05rem + 0.8vw, 1.625rem), 1.2 to 1.35): the line under a heading at regular weight; cities, years and gear group names in bold.
- **Body** (400, 1.125rem, 1.55): running text, up to 62 characters wide. Menu links use the same size at 600.
- **Button** (750, 1.125rem, 1.2): button labels in sentence case.
- **Small** (400, 0.9375rem, 1.35): the band and year under an album. The smallest size on the site.

### Named Rules

**The Straight Face Rule.** Display lettering is plain League Gothic. No stretched, mixed-width, distorted or novelty letters, and no letter-by-letter effects. The joke is in the words.

**The Nothing Above the Heading Rule.** A section starts with its heading. No small spaced labels, eyebrows or numbers above it. If a section needs explaining, put a full sentence underneath.

**The Two Voices Rule.** League Gothic is for the name, headings, dates and big figures. Everything else is Schibsted Grotesk in sentence case.

## Layout

Each section is a full-width field with generous padding above and below (clamp(64px, 9vw, 128px)). Its content sits in a centered shell, 1360px wide at most including side padding (clamp(20px, 4vw, 48px)), and lines up on the left edge.

The home page runs in the order fans need it: hero, shows, watch, records, bio, gear, contact. Coloured fields break up the night sections. Where two night sections meet, the second drops its top padding.

The hero fills the screen apart from a strip at the bottom, so the ember shows section is already in view. The photo keeps his face clear, and the name, bands and buttons sit on the floor of the picture.

| Width | Change |
|---|---|
| Up to 480px | The hero buttons stretch to share the row |
| Up to 640px | His name breaks into two lines |
| 720px | Show rows go from stacked to four columns, and the Play button moves onto the video poster |
| 760px | Albums go from two columns to four |
| 820px (`nav`) | The full menu replaces the menu button |
| 900px | The bio puts the 700+ figure and the text side by side, under a full-width heading |
| 880px | Below this the empty floor beside the playable kit is cropped, so the whole kit fills the width. A finger that just misses a small piece still hits it |

Phones held sideways get a shorter hero and a smaller one-line name, so the text stays off his face.

## Elevation & Depth

There are no shadows and no blur. Sections separate by colour, and rows separate by 2px rules. The header is solid night, not translucent.

The one tonal layer is the hero shade: a gradient of night that starts at the bottom of the photo and fades out before the middle of a desktop screen. It darkens only the floor under the text, so the kit and his skin keep their colour.

### Named Rules

**The Flat Field Rule.** No drop shadows, glows, blurs or glass. If something must stand out, give it a solid fill.

**The Lights On Rule.** Do not dim, tint or turn photos black and white. Shade only the part that carries text.

## Shapes

Every corner is square: buttons, photos, covers and the video. Circles appear only where the real thing is round, as drums and cymbals drawn to scale.

Lines are solid and take the text colour: 2px for rows, the footer and button outlines, 3px for focus, 4px under the current menu item and 6px under an album. The drawn icons are a play triangle and the drumstick menu button.

## Components

### Buttons

Solid, square and hard to miss. All are at least 56px tall with 12px 28px padding, a 2px border and bold sentence-case labels.

- **Ember:** ember fill, night text. The main action on the photo or on night. Hover turns the fill snow.
- **Night:** night fill, snow text. The main action on a coloured field. Hover turns it snow with night text.
- **Outline:** a 2px border in the text colour. The second action beside a solid one. Hover fills it. Over the photo it gets a 60% night fill so the label stays readable.
- **Hover timing:** 0.15s colour change. Buttons do not move.
- **Focus:** every control shares one outline: 3px, offset 4px, coloured to contrast with the section behind it. Snow on night, night on ember, tube and magenta.
- **Disabled and error states:** none exist, because the site has no forms.

### Text links

Bold, with a 2px underline offset 5px that thickens to 4px on hover. Standalone links are at least 44px tall to tap. Links inside a paragraph are semibold with the same thickening underline.

### Show rows (signature)

The date is the anchor, set large in League Gothic. Then come the city in bold with the venue below, the band and weekday as plain text, and a night "Tickets" button. Rows are split by 2px rules and grouped by year.

A row with tickets is one large link: on hover or focus a 4px line draws under the city and the button turns snow. The row itself keeps its colour. A row without tickets does not react. Festivals show their last day under the first. Past shows use the same rows without buttons. When there are no dates, a short dry line says so and links to where he can be followed.

### Album tiles

A square cover with nothing on top of it, then the title, the band and year (on two lines below 760px), and a 6px bar in the band's colour. The whole tile links to Spotify. On hover or focus the tile fills with the band's colour, the text turns night and moves in slightly. The band's colour also holds the place of a cover until it is loaded and wipes up over it.

### Playable kit (signature)

His kit rebuilt in 3D in the Drumeo studio (`blender/kit.py`), seen from above his empty seat. Every drum and cymbal is a real button that plays a recording of his own playing and flashes ember; a button below turns the kit to the front and back. Sizes come from Drumeo's gear list, positions from the session footage. The studio floor runs past the picture, so all four edges fade into Studio Night. Pointing at a line in the parts list outlines the piece on the kit, and the other way round. With reduced motion the view changes without the turn.

### Bands in the hero

Each band he plays in, in League Gothic with a 6px bar in its colour: the same bar its albums carry.

### Video

A full-width poster with a solid ember "Play" block in the corner, or a full-width bar below it on phones. YouTube loads only after a press, and without JavaScript the link opens YouTube.

### Navigation

A fixed solid night header with his full name in League Gothic on the left and plain links on the right. The current section gets a 4px ember bar. Below 820px, a button that says "Menu" opens a full-screen night menu with large League Gothic links; its icon is three drumsticks that cross into an X. The page behind cannot be scrolled or focused while it is open.

### Contact and footer

One magenta field ends every page: a question as the heading, one line of text, a night "Email Baard" button with the address beside it as selectable text, then the social links and credit under a 2px rule.

### Images

All photos, covers and the video poster go through Astro's `<Image>` component. The poster is fetched and resized at build, so visitors do not contact YouTube until they press Play.

### Motion

- **Entrance:** his name rises once from the floor of the photo as a single piece (0.9s, strong ease-out).
- **Section headings:** the same rise, one word after the other, once, as the heading scrolls in (0.7s a word, all words started within 0.45s).
- **Album covers:** wipe up over the band's colour, left to right, once, as they scroll in (0.8s, 0.09s apart).
- **Glitch:** while the records are on screen, one visible cover at random tears like a bad video feed for 0.55s, every 1.8 to 4.5 seconds. Never the cover being pointed at.
- **Hover:** 0.15s colour changes. The line under a show's city takes 0.25s. The menu icon takes 0.3s.
- **Scrolling:** smooth, through Lenis.
- **Reduced motion:** smooth scrolling, the heading and cover entrances and the glitch are off, and everything else finishes instantly.

**The One Entrance Rule.** One entrance on load, the photo fading up as the name rises. After that, each section heading and album cover enters once as it scrolls in, and one thing moves by itself: the glitch on the album covers.

## Do's and Don'ts

### Do:

- **Do** give a new section one flat colour from edge to edge, and set its text in night on colour or snow on night.
- **Do** start every section with its heading, and put any explanation in a full sentence below it.
- **Do** keep the dry, deadpan voice in headings, empty states and the 404 page.
- **Do** put easy to use ahead of loud: plain labels, large targets, shows first.
- **Do** give every band its own colour on the records.
- **Do** load fonts through Astro's Fonts API and images through Astro's `<Image>` component.
- **Do** keep photos and covers in their natural colour.
- **Do** respect the reduced-motion setting in anything that moves.

### Don't:

- **Don't** put eyebrows, small spaced labels or section numbers above headings.
- **Don't** use novelty, mixed-width or distorted lettering anywhere.
- **Don't** let the site read as a Leprous page, in colour, imagery or order.
- **Don't** use metal cliches: blackletter, skulls, blood red, grunge textures or anonymous black and white.
- **Don't** use the glitch, or anything else that moves by itself, outside the album covers.
- **Don't** set snow text on ember, blue, magenta or maple.
- **Don't** add shadows, blur, rounded corners or cards.
- **Don't** place text or badges on album covers.
