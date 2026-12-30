import {
    LayoutDashboard,
    BriefcaseBusiness,
    FileText,
    Sparkles,
    ChartNoAxesCombined,
    UserRound,
    Settings,
} from "lucide-react";


export const NAVIGATION_ITEMS = [
    {
        label: "Dashboard",
        path: "/dashboard",
        icon: LayoutDashboard,
    },
    {
        label: "Applications",
        path: "/applications",
        icon: BriefcaseBusiness,
    },
    {
        label: "Resumes",
        path: "/resumes",
        icon: FileText,
    },
    {
        label: "AI Matching",
        path: "/ai-matching",
        icon: Sparkles,
    },
    {
        label: "Analytics",
        path: "/analytics",
        icon: ChartNoAxesCombined,
    },
    {
        label: "Profile",
        path: "/profile",
        icon: UserRound,
    },
    {
        label: "Settings",
        path: "/settings",
        icon: Settings,
    },
];
