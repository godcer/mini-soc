import React from "react";
import { ComposableMap, Geographies, Geography, Marker } from "react-simple-maps";

// Standard GeoJSON for the world
const GEO_URL = "https://cdn.jsdelivr.net/npm/world-atlas@2/countries-110m.json";

// Mock coordinates for demo (Private IPs don't have real locations)
const MOCK_MARKERS = [
    { name: "Attacker 1", coordinates: [-74.006, 40.7128] }, // NY
    { name: "Attacker 2", coordinates: [12.4964, 41.9028] }, // Rome
    { name: "Attacker 3", coordinates: [139.6917, 35.6895] }, // Tokyo
    { name: "Attacker 4", coordinates: [-0.1276, 51.5074] }, // London
    { name: "Attacker 5", coordinates: [37.6173, 55.7558] }, // Moscow
    { name: "Attacker 6", coordinates: [116.4074, 39.9042] }, // Beijing
];

export default function ThreatMap() {
    return (
        <div className="bg-slate-900 rounded-xl border border-slate-800 overflow-hidden shadow-2xl relative h-[600px] w-full">
            <div className="absolute top-4 left-4 z-10">
                <h3 className="text-slate-300 font-bold uppercase text-sm tracking-wider bg-slate-900/80 p-2 rounded backdrop-blur-sm border border-slate-700">Live Threat Map</h3>
            </div>
            <ComposableMap
                projection="geoMercator"
                projectionConfig={{
                    scale: 120,
                }}
                className="w-full h-full bg-slate-950"
            >
                <Geographies geography={GEO_URL}>
                    {({ geographies }) =>
                        geographies.map((geo) => (
                            <Geography
                                key={geo.rsmKey}
                                geography={geo}
                                fill="#1e293b"
                                stroke="#334155"
                                strokeWidth={0.5}
                                style={{
                                    default: { outline: "none" },
                                    hover: { fill: "#334155", outline: "none" },
                                    pressed: { outline: "none" },
                                }}
                            />
                        ))
                    }
                </Geographies>
                {MOCK_MARKERS.map(({ name, coordinates }) => (
                    <Marker key={name} coordinates={coordinates}>
                        <circle r={4} fill="#ef4444" stroke="#fff" strokeWidth={1} className="animate-pulse" />
                    </Marker>
                ))}
            </ComposableMap>
        </div>
    );
}
