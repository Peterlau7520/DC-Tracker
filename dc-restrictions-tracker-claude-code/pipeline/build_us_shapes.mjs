// Build compact SVG paths for US states (us-atlas states-albers-10m, 975x610 viewport)
import {readFileSync, writeFileSync} from 'node:fs';
import {feature, mesh} from 'topojson-client';
import {geoPath, geoCentroid} from 'd3-geo';

const us = JSON.parse(readFileSync('node_modules/us-atlas/states-albers-10m.json', 'utf8'));
const ABBR = {
  'Alabama': 'AL', 'Alaska': 'AK', 'Arizona': 'AZ', 'Arkansas': 'AR', 'California': 'CA', 'Colorado': 'CO', 'Connecticut': 'CT',
  'Delaware': 'DE', 'District of Columbia': 'DC', 'Florida': 'FL', 'Georgia': 'GA', 'Hawaii': 'HI', 'Idaho': 'ID', 'Illinois': 'IL',
  'Indiana': 'IN', 'Iowa': 'IA', 'Kansas': 'KS', 'Kentucky': 'KY', 'Louisiana': 'LA', 'Maine': 'ME', 'Maryland': 'MD',
  'Massachusetts': 'MA', 'Michigan': 'MI', 'Minnesota': 'MN', 'Mississippi': 'MS', 'Missouri': 'MO', 'Montana': 'MT',
  'Nebraska': 'NE', 'Nevada': 'NV', 'New Hampshire': 'NH', 'New Jersey': 'NJ', 'New Mexico': 'NM', 'New York': 'NY',
  'North Carolina': 'NC', 'North Dakota': 'ND', 'Ohio': 'OH', 'Oklahoma': 'OK', 'Oregon': 'OR', 'Pennsylvania': 'PA',
  'Rhode Island': 'RI', 'South Carolina': 'SC', 'South Dakota': 'SD', 'Tennessee': 'TN', 'Texas': 'TX', 'Utah': 'UT',
  'Vermont': 'VT', 'Virginia': 'VA', 'Washington': 'WA', 'West Virginia': 'WV', 'Wisconsin': 'WI', 'Wyoming': 'WY'
};
const path = geoPath(null).digits(1);
const states = feature(us, us.objects.states).features
  .filter((f) => ABBR[f.properties.name])
  .map((f) => {
    const [cx, cy] = path.centroid(f);
    return {abbr: ABBR[f.properties.name], name: f.properties.name, d: path(f), cx: Math.round(cx * 10) / 10, cy: Math.round(cy * 10) / 10};
  });
const borders = path(mesh(us, us.objects.states, (a, b) => a !== b));
const out = {width: 975, height: 610, projection: 'geoAlbersUsa scale 1300 translate [487.5,305]', states, borders};
const js = '// US state outlines: us-atlas 3 (Census Bureau 2017 cartographic boundaries), d3.geoAlbersUsa 975x610.\nwindow.DCM_US = ' + JSON.stringify(out) + ';\n';
writeFileSync(process.argv[2], js);
console.log(states.length, 'states;', js.length, 'bytes');
