import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { motion, AnimatePresence } from 'framer-motion';
import {
    LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer
} from 'recharts';
import {
    Play, RotateCcw, Activity, Map as MapIcon,
    Settings, Info, TrendingDown, Target, Zap
} from 'lucide-react';

const API_BASE = '/api';

const App = () => {
    const [problems, setProblems] = useState([]);
    const [selectedProblem, setSelectedProblem] = useState(null);
    const [currentRun, setCurrentRun] = useState(null);
    const [iterations, setIterations] = useState([]);
    const [loading, setLoading] = useState(false);

    const pollInterval = useRef(null);

    useEffect(() => {
        fetchProblems();
        return () => clearInterval(pollInterval.current);
    }, []);

    const fetchProblems = async () => {
        try {
            const res = await axios.get(`${API_BASE}/problems`);
            if (res.data.length === 0) {
                // Auto-seed if database is empty
                const seedRes = await axios.post(`${API_BASE}/problems/seed`);
                setProblems(seedRes.data);
                if (seedRes.data.length > 0) {
                    setSelectedProblem(seedRes.data[0]);
                }
            } else {
                setProblems(res.data);
                if (!selectedProblem) {
                    setSelectedProblem(res.data[0]);
                }
            }
        } catch (err) {
            console.error("Error fetching problems", err);
        }
    };

    const seedProblems = async () => {
        setLoading(true);
        try {
            const res = await axios.post(`${API_BASE}/problems/seed`);
            setProblems(res.data);
            if (res.data.length > 0) {
                // Determine which one to select (prefer Geometric Circle or first one)
                const target = res.data.find(p => p.name === "Geometric Circle") || res.data[0];
                setSelectedProblem(target);
            }
        } catch (err) {
            console.error("Error seeding problems", err);
        } finally {
            setLoading(false);
        }
    };

    const createDefaultProblem = async () => {
        const numCities = 12;
        const cities = Array.from({ length: numCities }, () => [
            Math.random() * 800,
            Math.random() * 500
        ]);
        try {
            const res = await axios.post(`${API_BASE}/problems`, {
                name: `Dataset #${problems.length + 1}`,
                cities
            });
            setProblems([...problems, res.data]);
            setSelectedProblem(res.data);
        } catch (err) {
            console.error("Error creating problem", err);
        }
    };

    const startRun = async (algo) => {
        if (!selectedProblem) return;
        setLoading(true);
        setIterations([]);
        try {
            const res = await axios.post(`${API_BASE}/runs`, {
                problem_id: selectedProblem.id,
                algorithm_type: algo,
                params: algo === 'QIA'
                    ? { tunneling_prob: 0.1, beta: 1.0, max_iter: 1000 }
                    : { initial_temp: 100, cooling_rate: 0.995, max_iter: 1000 }
            });
            setCurrentRun(res.data);
            startPolling(res.data.id);
        } catch (err) {
            console.error("Error starting run", err);
            setLoading(false);
        }
    };

    const startPolling = (runId) => {
        clearInterval(pollInterval.current);
        pollInterval.current = setInterval(async () => {
            try {
                const [runRes, iterRes] = await Promise.all([
                    axios.get(`${API_BASE}/runs/${runId}`),
                    axios.get(`${API_BASE}/runs/${runId}/iterations`)
                ]);

                setCurrentRun(runRes.data);
                setIterations(iterRes.data);

                if (runRes.data.best_distance !== null) {
                    clearInterval(pollInterval.current);
                    setLoading(false);
                }
            } catch (err) {
                console.error("Polling error", err);
                clearInterval(pollInterval.current);
                setLoading(false);
            }
        }, 1000);
    };

    const renderPath = () => {
        if (!selectedProblem) return null;
        const cities = selectedProblem.cities;
        const bestPath = currentRun?.best_path || iterations[iterations.length - 1]?.path;

        return (
            <div style={{ position: 'relative', overflow: 'hidden', borderRadius: 'var(--radius-md)', background: 'hsla(var(--bg-surface) / 0.5)' }}>
                <svg width="100%" height="450" viewBox="0 0 850 550">
                    <AnimatePresence>
                        {bestPath && bestPath.length > 0 && bestPath.map((cityIdx, i) => {
                            const nextIdx = bestPath[(i + 1) % bestPath.length];
                            const c1 = cities[cityIdx];
                            const c2 = cities[nextIdx];
                            if (!c1 || !c2) return null; // Defensive check
                            return (
                                <motion.line
                                    initial={{ pathLength: 0, opacity: 0 }}
                                    animate={{ pathLength: 1, opacity: 1 }}
                                    transition={{ duration: 0.5, delay: i * 0.02 }}
                                    key={`edge-${selectedProblem.id}-${i}`}
                                    x1={c1[0] + 25} y1={c1[1] + 25}
                                    x2={c2[0] + 25} y2={c2[1] + 25}
                                    stroke="hsl(var(--primary))"
                                    strokeWidth="2"
                                    strokeLinecap="round"
                                    strokeOpacity="0.6"
                                />
                            );
                        })}
                    </AnimatePresence>
                    {cities.map((city, idx) => (
                        <motion.g
                            initial={{ scale: 0 }}
                            animate={{ scale: 1 }}
                            transition={{ type: 'spring', damping: 12, delay: idx * 0.03 }}
                            key={`city-${selectedProblem.id}-${idx}`}
                        >
                            <circle cx={city[0] + 25} cy={city[1] + 25} r="5" fill="hsl(var(--secondary))" />
                            <circle cx={city[0] + 25} cy={city[1] + 25} r="10" fill="hsl(var(--secondary))" fillOpacity="0.1" />
                        </motion.g>
                    ))}
                </svg>
            </div>
        );
    };

    return (
        <div className="app-container">
            <div className="bg-mesh"></div>

            <motion.header
                initial={{ y: -50, opacity: 0 }}
                animate={{ y: 0, opacity: 1 }}
                transition={{ duration: 0.8, ease: "easeOut" }}
            >
                <h1>Quantum TSP Explorer</h1>
            </motion.header>

            <div className="grid-layout">
                <motion.aside
                    className="glass-panel"
                    initial={{ x: -100, opacity: 0 }}
                    animate={{ x: 0, opacity: 1 }}
                    transition={{ duration: 0.6, delay: 0.2 }}
                >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '2rem' }}>
                        <div style={{ padding: '8px', background: 'hsla(var(--primary) / 0.1)', borderRadius: '12px' }}>
                            <Settings size={24} color="hsl(var(--primary))" />
                        </div>
                        <h2 style={{ fontSize: '1.25rem', fontWeight: 700 }}>Configuration</h2>
                    </div>

                    <div style={{ marginBottom: '2rem' }}>
                        <label>Dataset Selection</label>
                        <select
                            value={selectedProblem?.id || ''}
                            onChange={(e) => setSelectedProblem(problems.find(p => p.id === parseInt(e.target.value)))}
                        >
                            {problems.map(p => <option key={p.id} value={p.id}>{p.name}</option>)}
                        </select>
                    </div>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', marginBottom: '1.5rem' }}>
                        <button className="primary-btn" onClick={createDefaultProblem} disabled={loading}>
                            <RotateCcw size={18} /> Add Random dataset
                        </button>
                        <button
                            className="primary-btn"
                            style={{ background: 'hsla(var(--text-main) / 0.05)', color: 'hsl(var(--text-main))', border: '1px solid hsla(var(--text-main) / 0.1)' }}
                            onClick={seedProblems}
                            disabled={loading}
                        >
                            <Info size={18} /> Seed Standard Datasets
                        </button>
                    </div>

                    <div style={{ borderTop: '1px solid hsla(var(--text-main) / 0.05)', pt: '1.5rem', mt: '1rem' }}>
                        <label style={{ mb: '1rem', display: 'block' }}>Algorithm Engine</label>
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                            <button
                                className="primary-btn"
                                style={{ background: 'hsla(var(--text-main) / 0.05)', color: 'hsl(var(--text-main))', border: '1px solid hsla(var(--text-main) / 0.1)' }}
                                onClick={() => startRun('SA')}
                                disabled={loading || !selectedProblem}
                            >
                                <TrendingDown size={18} /> Simulated Annealing
                            </button>
                            <button
                                className="primary-btn"
                                onClick={() => startRun('QIA')}
                                disabled={loading || !selectedProblem}
                            >
                                <Zap size={18} /> Quantum-Inspired
                            </button>
                        </div>
                    </div>

                    {currentRun && (
                        <motion.div
                            initial={{ opacity: 0, height: 0 }}
                            animate={{ opacity: 1, height: 'auto' }}
                            style={{ mt: '2rem', pt: '1.5rem', borderTop: '1px solid hsla(var(--text-main) / 0.05)' }}
                        >
                            <label>Execution Status</label>
                            <div className="stat-card" style={{ marginBottom: '0.8rem' }}>
                                <div style={{ fontSize: '0.75rem', color: 'hsl(var(--text-dim))' }}>Best Distance Found</div>
                                <div className="stat-value">
                                    {currentRun.best_distance?.toFixed(2) || (iterations.length > 0 ? iterations[iterations.length - 1].distance.toFixed(2) : '---')}
                                </div>
                            </div>
                            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.875rem' }}>
                                <span style={{ color: 'hsl(var(--text-dim))' }}>Engine:</span>
                                <span style={{ fontWeight: 600, color: 'hsl(var(--primary))' }}>{currentRun.algorithm_type === 'SA' ? 'Simulated Annealing' : 'Quantum-Inspired'}</span>
                            </div>
                        </motion.div>
                    )}
                </motion.aside>

                <main style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
                    <motion.section
                        className="glass-panel"
                        initial={{ y: 20, opacity: 0 }}
                        animate={{ y: 0, opacity: 1 }}
                        transition={{ duration: 0.6, delay: 0.4 }}
                    >
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                                <div style={{ padding: '8px', background: 'hsla(var(--secondary) / 0.1)', borderRadius: '12px' }}>
                                    <MapIcon size={24} color="hsl(var(--secondary))" />
                                </div>
                                <h2 style={{ fontSize: '1.25rem', fontWeight: 700 }}>Optimal Path Visualization</h2>
                            </div>
                            {loading && (
                                <motion.div
                                    animate={{ rotate: 360 }}
                                    transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
                                    style={{ color: 'hsl(var(--primary))' }}
                                >
                                    <Zap size={20} />
                                </motion.div>
                            )}
                        </div>
                        {renderPath()}
                    </motion.section>

                    <motion.section
                        className="glass-panel"
                        initial={{ y: 20, opacity: 0 }}
                        animate={{ y: 0, opacity: 1 }}
                        transition={{ duration: 0.6, delay: 0.5 }}
                    >
                        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '1.5rem' }}>
                            <div style={{ padding: '8px', background: 'hsla(var(--accent) / 0.1)', borderRadius: '12px' }}>
                                <Activity size={24} color="hsl(var(--accent))" />
                            </div>
                            <h2 style={{ fontSize: '1.25rem', fontWeight: 700 }}>Convergence Performance</h2>
                        </div>
                        <div className="chart-container">
                            <ResponsiveContainer width="100%" height="100%">
                                <LineChart data={iterations} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                                    <defs>
                                        <linearGradient id="lineGradient" x1="0" y1="0" x2="0" y2="1">
                                            <stop offset="5%" stopColor="hsl(var(--primary))" stopOpacity={0.3} />
                                            <stop offset="95%" stopColor="hsl(var(--primary))" stopOpacity={0} />
                                        </linearGradient>
                                    </defs>
                                    <CartesianGrid strokeDasharray="3 3" stroke="hsla(var(--text-main) / 0.05)" vertical={false} />
                                    <XAxis
                                        dataKey="iteration_num"
                                        stroke="hsl(var(--text-dim))"
                                        fontSize={12}
                                        tickLine={false}
                                        axisLine={false}
                                    />
                                    <YAxis
                                        stroke="hsl(var(--text-dim))"
                                        fontSize={12}
                                        tickLine={false}
                                        axisLine={false}
                                        domain={['auto', 'auto']}
                                        width={40}
                                    />
                                    <Tooltip
                                        contentStyle={{
                                            background: 'hsla(var(--bg-surface) / 0.9)',
                                            backdropFilter: 'blur(8px)',
                                            border: '1px solid hsla(var(--text-main) / 0.1)',
                                            borderRadius: '12px',
                                            boxShadow: 'var(--shadow-premium)'
                                        }}
                                        itemStyle={{ color: 'hsl(var(--primary))', fontWeight: 600 }}
                                    />
                                    <Line
                                        type="monotone"
                                        dataKey="distance"
                                        name="Distance"
                                        stroke="hsl(var(--primary))"
                                        strokeWidth={3}
                                        dot={false}
                                        isAnimationActive={true}
                                        animationDuration={1000}
                                    />
                                </LineChart>
                            </ResponsiveContainer>
                        </div>
                    </motion.section>
                </main>
            </div>
        </div>
    );
};

export default App;
