import { create } from "zustand";

type UIState = {
  leadSearch: string;
  selectedLeadId: string | null;
  setLeadSearch: (value: string) => void;
  setSelectedLeadId: (value: string | null) => void;
};

export const useUIStore = create<UIState>((set) => ({
  leadSearch: "",
  selectedLeadId: null,
  setLeadSearch: (value) => set({ leadSearch: value }),
  setSelectedLeadId: (value) => set({ selectedLeadId: value })
}));
