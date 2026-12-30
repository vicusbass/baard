import type { ImageMetadata } from 'astro';
import aphelion from './assets/covers/aphelion.webp';
import dreamChaser from './assets/covers/dream-chaser.webp';
import malina from './assets/covers/malina.webp';
import melodiesOfAtonement from './assets/covers/melodies-of-atonement.webp';
import pitfalls from './assets/covers/pitfalls.webp';
import theCongregation from './assets/covers/the-congregation.webp';
import universalChaos from './assets/covers/universal-chaos.webp';
import winterThrice from './assets/covers/winter-thrice.webp';

export const spotifyArtist = 'https://open.spotify.com/artist/4lgrzShsg2FLA89UM2fdO5';

export interface Social {
  abbr: string;
  menuLabel: string;
  name: string;
  url: string;
}

export const socials: Social[] = [
  {
    abbr: 'IG',
    menuLabel: 'IG',
    name: 'Instagram',
    url: 'https://www.instagram.com/baardkolstadofficial/',
  },
  {
    abbr: 'YT',
    menuLabel: 'YT',
    name: 'YouTube',
    url: 'https://www.youtube.com/BaardKolstad',
  },
  {
    abbr: 'FB',
    menuLabel: 'FB',
    name: 'Facebook',
    url: 'https://www.facebook.com/BaardKolstadOfficial/',
  },
  {
    abbr: 'SP',
    menuLabel: 'SPOTIFY',
    name: 'Spotify',
    url: spotifyArtist,
  },
];

export interface Album {
  title: string;
  band: string;
  year: string;
  cover: ImageMetadata;
  url: string;
}

export const albums: Album[] = [
  {
    title: 'Melodies of Atonement',
    band: 'LEPROUS',
    year: '2024',
    cover: melodiesOfAtonement,
    url: 'https://open.spotify.com/album/7che370riS3bsNt3wKq0sI',
  },
  {
    title: 'Aphelion',
    band: 'LEPROUS',
    year: '2021',
    cover: aphelion,
    url: 'https://open.spotify.com/album/1FqPZscG7gDH6utCpoWnkG',
  },
  {
    title: 'Pitfalls',
    band: 'LEPROUS',
    year: '2019',
    cover: pitfalls,
    url: 'https://open.spotify.com/album/1A5H6pesxiKqvVFGMKprSM',
  },
  {
    title: 'Malina',
    band: 'LEPROUS',
    year: '2017',
    cover: malina,
    url: 'https://open.spotify.com/album/0DvboP39IwpnJU9QrKIpDW',
  },
  {
    title: 'The Congregation',
    band: 'LEPROUS',
    year: '2015',
    cover: theCongregation,
    url: 'https://open.spotify.com/album/0BTCS1O61sSYZ8o5kCqx03',
  },
  {
    title: 'Dream Chaser',
    band: 'RENDEZVOUS POINT',
    year: '2024',
    cover: dreamChaser,
    url: 'https://open.spotify.com/album/0EoTgMQbkcCprkuVcLuJsE',
  },
  {
    title: 'Universal Chaos',
    band: 'RENDEZVOUS POINT',
    year: '2019',
    cover: universalChaos,
    url: 'https://open.spotify.com/album/0Y0ePzJHJBkqbepJUqGHA3',
  },
  {
    title: 'Winter Thrice',
    band: 'BORKNAGAR',
    year: '2016',
    cover: winterThrice,
    url: 'https://open.spotify.com/album/0gEVAS1nvmQr5yHyuZ3eu4',
  },
];

export interface Show {
  /** Local calendar date of the show, or a festival's first day, as YYYY-MM-DD. */
  date: string;
  /** Last day of a multi-day festival, as YYYY-MM-DD. */
  endDate?: string;
  venue: string;
  city: string;
  tag: 'LEPROUS' | 'CLINIC' | 'SOLO';
  /** Where to buy tickets. Without it, the row shows no ticket link. */
  ticketUrl?: string;
}

/** Any order: the tour section sorts these and moves finished shows to /past-shows/. */
export const shows: Show[] = [
  { date: '2026-09-12', venue: 'Sentrum Scene', city: 'Oslo, Norway', tag: 'LEPROUS' },
  { date: '2026-09-18', venue: 'Huxleys Neue Welt', city: 'Berlin, Germany', tag: 'LEPROUS' },
  { date: '2026-10-02', venue: '013 Poppodium', city: 'Tilburg, Netherlands', tag: 'LEPROUS' },
  { date: '2026-10-14', venue: 'Drum City — solo clinic', city: 'Oslo, Norway', tag: 'CLINIC' },
  { date: '2026-11-07', venue: 'Electric Ballroom', city: 'London, UK', tag: 'LEPROUS' },
  {
    date: '2026-11-21',
    venue: 'Drumeo Studios — clinic',
    city: 'Abbotsford, Canada',
    tag: 'CLINIC',
  },
  {
    date: '2027-01-09',
    venue: 'IF Performance Hall Beşiktaş — with Greyson Nekrutman',
    city: 'Istanbul, Türkiye',
    tag: 'SOLO',
    ticketUrl:
      'https://biletinial.com/tr-tr/muzik/drum-show-istanbul-greyson-nekrutman-baard-kolstad',
  },
  {
    date: '2027-01-14',
    venue: 'Kilden Performing Arts Centre',
    city: 'Kristiansand, Norway',
    tag: 'LEPROUS',
    ticketUrl: 'https://kilden.com/program/49737-leprous-melodies-of-atonement-tour/',
  },
  {
    date: '2027-01-15',
    venue: 'Bryggeriet',
    city: 'Tromsø, Norway',
    tag: 'LEPROUS',
    ticketUrl: 'https://www.ticketmaster.no/event/836563618',
  },
  {
    date: '2027-01-16',
    venue: 'Stormen Konserthus',
    city: 'Bodø, Norway',
    tag: 'LEPROUS',
    ticketUrl: 'https://billetter.stormen.no/nb/buyingflow/tickets/48451/97633',
  },
  {
    date: '2027-06-30',
    endDate: '2027-07-03',
    venue: 'Resurrection Fest',
    city: 'Viveiro, Spain',
    tag: 'LEPROUS',
    ticketUrl: 'https://www.resurrectionfest.es/en/',
  },
  {
    date: '2027-07-23',
    endDate: '2027-07-24',
    venue: 'Malstrøm',
    city: 'Hønefoss, Norway',
    tag: 'LEPROUS',
    ticketUrl: 'https://malstromfestivalen.no/',
  },
];
