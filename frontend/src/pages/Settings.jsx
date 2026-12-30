
import { Settings as SettingsIcon } from "lucide-react";
import PlaceholderPage from "../components/ui/PlaceholderPage";

function Settings() {
  return (
    <PlaceholderPage
      title="Settings"
      description="Manage your application preferences."
      icon={SettingsIcon}
      message="Account preferences and additional application settings will be introduced as the project evolves."
    />
  );
}

export default Settings;
