// Anything else under /api
import { no } from '../../server/shared.js';
export const onRequest = () => no(404, 'There’s nothing here.');
