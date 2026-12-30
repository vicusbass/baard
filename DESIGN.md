---
name: Baard Kolstad
description: A dim studio where only the cymbals catch light.
colors:
  ink: "#151311"
  bone: "#e9e4dc"
  brass: "#c9a36a"
typography:
  display:
    fontFamily: "Space Grotesk Variable, Space Grotesk, ui-sans-serif, system-ui, sans-serif"
    fontSize: "clamp(52px, 11vw, 124px)"
    fontWeight: 700
    lineHeight: 0.94
    letterSpacing: "-0.015em"
  headline:
    fontFamily: "Space Grotesk Variable, Space Grotesk, ui-sans-serif, system-ui, sans-serif"
    fontSize: "clamp(26px, 4vw, 40px)"
    fontWeight: 700
    letterSpacing: "-0.01em"
  title:
    fontFamily: "Space Grotesk Variable, Space Grotesk, ui-sans-serif, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 600
  body:
    fontFamily: "Space Grotesk Variable, Space Grotesk, ui-sans-serif, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.75
  body-small:
    fontFamily: "Space Grotesk Variable, Space Grotesk, ui-sans-serif, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.7
  button:
    fontFamily: "Space Grotesk Variable, Space Grotesk, ui-sans-serif, system-ui, sans-serif"
    fontSize: "12px"
    letterSpacing: "0.18em"
  label:
    fontFamily: "Space Grotesk Variable, Space Grotesk, ui-sans-serif, system-ui, sans-serif"
    fontSize: "11px"
    letterSpacing: "0.1em"
  eyebrow:
    fontFamily: "Space Grotesk Variable, Space Grotesk, ui-sans-serif, system-ui, sans-serif"
    fontSize: "11px"
    letterSpacing: "0.32em"
rounded:
  tight: "2px"
  image: "4px"
  card: "6px"
  full: "9999px"
spacing:
  page-inline: "clamp(20px, 5vw, 56px)"
  section-top: "clamp(64px, 10vw, 120px)"
  card-padding: "clamp(20px, 3vw, 28px)"
  row-block: "clamp(16px, 2.5vw, 22px)"
  grid-gap: "14px"
components:
  button-solid:
    backgroundColor: "{colors.brass}"
    textColor: "{colors.ink}"
    typography: "{typography.button}"
    rounded: "{rounded.tight}"
    padding: "14px 24px"
  button-outline:
    textColor: "{colors.brass}"
    typography: "{typography.button}"
    rounded: "{rounded.tight}"
    padding: "13px 22px"
  button-outline-hover:
    backgroundColor: "{colors.brass}"
    textColor: "{colors.ink}"
  social-button:
    textColor: "{colors.bone}"
    rounded: "{rounded.full}"
    size: "44px"
  social-button-hover:
    backgroundColor: "{colors.brass}"
    textColor: "{colors.ink}"
  gear-card:
    rounded: "{rounded.card}"
    padding: "{spacing.card-padding}"
  tag:
    typography: "{typography.label}"
    rounded: "{rounded.tight}"
    padding: "5px 10px"
---

# Design System: Baard Kolstad

## Overview

**Creative North Star: "Brass in a Dark Room"**

The site is a dim studio seen from just behind the glass. The room is near-black and slightly warm, the text is the soft off-white of a drumhead, and brass is the cymbal edge that catches the light. The photograph of Baard behind the kit sets all three colors, and the interface borrows them.

Everything around the music stays quiet. Surfaces are flat, lines are hairlines, and one typeface does all the talking. That stillness gives the photograph, the album art and the dates room, and it lets dry one-line headings land without help.

The calm breaks in one way only: a glitch, like a bad video feed, that briefly hits his name and the album covers. It is the signature effect, and it stays in those two places. The site also rejects the look its genre invites: no blackletter, skulls, blood red or grunge.

**Key Characteristics:**

- Near-black, warm, always dark
- Brass for dates, labels, links and actions
- One typeface, from 11px labels to a 124px name
- Flat surfaces separated by hairlines
- Real photography and real album art, never decoration
- One signature glitch, in two places

## Colors

A warm, nearly monochrome room with a single metallic accent.

### Primary

- **Cymbal Brass** (#c9a36a): dates, stat figures, section labels, gear and clinic tags, the contact link, focus outlines and text selection. It fills a shape only on the solid button, and on the outline and social buttons on hover. Faint tints mark a hovered show row (6%) and the contact panel (a 7% to 0% gradient).

### Neutral

- **Studio Ink** (#151311): the page background, the text color on brass, and the base for the header (70%), the phone menu (97%) and the hero gradient.
- **Drumhead Bone** (#e9e4dc): headings and primary text at full strength. Every softer text and line color is bone at lower opacity.

| Bone opacity | Use |
|---|---|
| 80% | Body text, links at rest |
| 60 to 65% | Card text, captions, cities, years, band names |
| 55% | Stat labels, the lowest in use for text |
| 8 to 20% | Hairline borders and dividers |
| 2% | Gear card fill |

Brass is the only accent in use today. The glitch flashes a cool blue (rgba(127, 180, 230, 0.8)) for a fraction of a second; that blue appears nowhere else.

### Named Rules

**The Bone Opacity Rule.** Softer text is bone at lower opacity, never a separate grey. Do not go below 55% for text: 50% measures about 4.4:1 on ink and fails the 4.5:1 contrast standard.

**The Lights Stay Down Rule.** The site is always dark. There is no light theme and no light section.

## Typography

**Display, Body and Label Font:** Space Grotesk Variable (with ui-sans-serif, system-ui, sans-serif), self-hosted.

**Character:** a geometric sans with slightly odd letterforms, which keeps large type from feeling corporate. Weight, size and letter spacing create the hierarchy; the family never changes.

### Hierarchy

- **Display** (700, clamp(52px, 11vw, 124px), 0.94): his name in the hero, one word per line. Used once.
- **Headline** (700, clamp(26px, 4vw, 40px), -0.01em): one per section, and the past shows page title.
- **Title** (600, 16px): gear card names. Venues run from 14 to 17px, album titles are 14px, and the contact and empty-state headings run from 17 to 21px.
- **Body** (400, 16px, 1.75, or 1.7 on phones): the bio, at 80% bone.
- **Body small** (400, 14px, 1.7): gear descriptions and supporting lines, at 65% bone.
- **Button** (12px, 0.18em, capitals): both button styles. The solid button is weight 600, the outline button 400.
- **Label** (11px, 0.1em to 0.14em, capitals): tags, band names and years.
- **Eyebrow** (11px, 0.32em, brass capitals): the short label above each home page section heading. The past shows page does without one.

### Named Rules

**The Eleven Pixel Rule.** Nothing is set smaller than 11px.

**The One Voice Rule.** Space Grotesk sets everything. Show contrast with weight, size and spacing, not a second typeface.

## Layout

One centered column (1160px maximum, including side padding of clamp(20px, 5vw, 56px)) runs down the page. The hero is the exception: it fills the screen edge to edge, with its text at the bottom on the same column. The header also runs the full width.

Sections are separated by space alone (clamp(64px, 10vw, 120px) above each), with no background changes. A section opens with a headline on the left and, where useful, a short note on the right.

Layouts change where the content needs it, not at device sizes:

| Width | Change |
|---|---|
| 480 to 719px | The bio photo switches from a 4:5 crop to its full 3:2 frame |
| 560px | Show tags and ticket links move from under the venue to the end of the row |
| 600px | Albums go from two columns to as many 220px columns as fit |
| 640px | Gear goes to two columns, with the third card filling its row |
| 720px (`nav`) | The full menu replaces the drumstick menu button, and the bio goes to two columns |
| 964px | Gear goes to three columns |

Everything fits without sideways scrolling down to 280px.

## Elevation & Depth

There are no shadows. Depth comes from hairline borders, very faint tints and the photograph itself. The header, phone menu and photo caption blur what is behind them (12px, 10px and 4px) so text stays readable over the image.

The hero gradient does the same job: it darkens the photo to 72% ink at 58% of its height, which keeps the band line readable over the drums.

### Named Rules

**The Flat Room Rule.** No drop shadows and no glow, at rest or on hover. If something needs to stand apart, give it a hairline border or a faint tint.

## Shapes

Corners are tight and get slightly softer as things get larger: 2px on buttons, tags and size chips, 4px on photos and album covers, 6px on cards and the contact panel. Only the social buttons and the "ON TOUR" dot are fully round.

Borders are always 1px. Lists use a single line under each row, not boxes. The one drawn icon is the phone menu button: three drumsticks that cross into an X when opened.

## Components

### Buttons

Plain and precise, set in small, widely spaced capitals.

- **Solid:** brass fill, ink text, 2px corners, 14px 24px padding. Hover drops it to 85% opacity over 0.25s. Used for the contact action.
- **Outline:** brass text with a 50% brass border, 13px 22px padding. Hover fills it with brass and turns the text ink. Used for "See tour dates".
- **Social:** 44px circle with a 35% bone border and a two-letter label. Hover fills it with brass.
- **Focus:** every control shares one outline: 2px brass, offset 3px.
- **Disabled and error states:** none exist, because the site has no forms.

### Text links

Weight 600 at 14px, underlined with a 4px offset. The underline is a faint 30 to 40% tint at rest and turns full brass on hover. Links are at least 44px tall to tap.

### Tags and size chips

- **Tags:** 11px capitals in a 1px border with 5px 10px padding. Band and solo tags use 60% bone with a 20% bone border; clinic tags use brass with a 50% brass border.
- **Size chips:** the same shape in 75% bone, listing drum sizes.

### Gear cards

2% bone fill, 14% bone border and 6px corners, with a name on the left and a brass label on the right. The border turns brass on hover. They do not lift, because they are not links.

### Album tiles

A square cover with 4px corners and a 12% bone border, with the title and then the band and year below. Nothing sits on top of the artwork. The whole tile is one link: it rises 4px on hover and the title turns brass.

### Show rows (signature)

The date is the anchor: a fixed 76px column in brass, then the venue and city, then the tag and ticket link. Festivals add their last day under the first. Rows are divided by one hairline and take a 6% brass tint on hover. On the past shows page the dates fade to 65% bone and ticket links disappear.

### Contact panel

The one highlighted block on the page: a 35% brass border, 6px corners and a faint brass tint fading from left to right, with a short heading and line of text on the left and the solid button on the right.

### Navigation

A fixed header with "BK" on the left and small spaced capitals on the right, Contact in brass. Below 720px it becomes a full-screen menu with large bold links (clamp(34px, 9vw, 48px)). The page behind it cannot be scrolled or focused while it is open.

### Motion (signature)

- **Entrance:** his name rises letter by letter as the photo settles from 106% to 100% scale. Below the hero, blocks fade up 22px and album tiles pop in with a slight tilt, once each.
- **Glitch:** one album cover at random flickers for 0.55s every 1.2 to 3 seconds, and his name for 0.5s every 4 to 8 seconds.
- **Hover:** 0.25s color changes. Only album tiles move.
- **Reduced motion:** the scroll entrances, glitches and smooth scrolling never start, and everything else finishes instantly and does not repeat.

## Do's and Don'ts

### Do:

- **Do** use brass (#c9a36a) for what a fan looks for first: dates, links and actions.
- **Do** soften text by lowering bone's opacity, and keep it at 55% or higher.
- **Do** separate things with 1px bone lines at 8 to 20% opacity.
- **Do** keep album art and photographs clear of overlaid labels, apart from the caption on the bio photo.
- **Do** make a lift on hover mean "this is a link".
- **Do** give every animation a reduced-motion fallback that stops it completely.

### Don't:

- **Don't** use metal cliches: blackletter type, skulls, blood red or grunge textures.
- **Don't** add drop shadows or glow.
- **Don't** add a light theme or light sections.
- **Don't** use the glitch anywhere except his name in the hero and the album covers.
- **Don't** set text smaller than 11px.
- **Don't** bring in a second typeface.
