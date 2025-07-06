import { useAuth } from "../context/AuthContext.tsx";
import { useNavigate } from "react-router-dom";
import { useEffect } from "react";

const Profile: React.FC = () => {
    const { user } = useAuth();
    const navigate = useNavigate();

    useEffect(() => {
        if (!user){
            navigate('/');
        }
    }), [user, navigate];

    if (!user) {
        return null;
    }

    return (
        <p>Hello, {user.email}!</p>
    )
}

export default Profile;