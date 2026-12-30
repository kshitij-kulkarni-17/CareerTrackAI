
import { UserRound } from "lucide-react";
import PlaceholderPage from "../components/ui/PlaceholderPage";

function Profile() {
  return (
    <PlaceholderPage
      title="My Profile"
      description="Manage your personal and professional information."
      icon={UserRound}
      message="Profile details, technical skills, experience and career preferences will be connected to the existing Django profile API."
    />
  );
}

export default Profile;
