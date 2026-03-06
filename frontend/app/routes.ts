import { type RouteConfig, index, route } from "@react-router/dev/routes";

export default [
  index("routes/home.tsx"),
  route("login", "routes/login.tsx"),
  route("rooms", "routes/rooms.tsx"),
  route("rooms/:roomId", "routes/room.tsx"),
] satisfies RouteConfig;
