import React, { createContext, useContext, useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';

const GameContext = createContext(null);

const IS_FREEZE = import.meta.env.VITE_FREEZE === '1';
const API_BASE_URL = (import.meta.env.VITE_ABYSS_API_URL || '')
    .replace(/\/$/, '');

const fetchGame = async () => {
    const url = IS_FREEZE
        ? '/api/game.json'
        : `${API_BASE_URL}/game`;

    const response = await fetch(
        url,
        IS_FREEZE ? {} : { credentials: 'include' },
    );

    if (!response.ok) {
        throw new Error(
            `Game manifest request failed: ${response.status}`);
    }
    return response.json();
};

const GameProvider = ({ children }) => {
    const {
        data: game,
        error,
        isLoading,
    } = useQuery({
        queryKey: ['game'],
        queryFn: fetchGame,
        staleTime: Infinity,
        retry: 1,
        refetchOnWindowFocus: false,
    });

    const value = useMemo(() => ({
        game,
        error,
        loading: isLoading,
        apiBaseUrl: IS_FREEZE ? '' : API_BASE_URL,
        assetUrl: (path) => {
            if (!path) return '';
            if (/^https?:\/\//.test(path)) return path;
            return `${IS_FREEZE ? '' : API_BASE_URL}${path}`;
        },
    }), [game, error, isLoading]);

    return (
        <GameContext.Provider value={value}>
            {children}
        </GameContext.Provider>
    );
};

export const useGame = () => {
    const context = useContext(GameContext);
    if (!context) {
        throw new Error('useGame must be used inside GameProvider');
    }
    return context;
};

export default GameProvider;
