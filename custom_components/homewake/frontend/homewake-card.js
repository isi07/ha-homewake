var I=globalThis,B=I.ShadowRoot&&(I.ShadyCSS===void 0||I.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,ee=Symbol(),be=new WeakMap,C=class{constructor(e,t,n){if(this._$cssResult$=!0,n!==ee)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=e,this.t=t}get styleSheet(){let e=this.o,t=this.t;if(B&&e===void 0){let n=t!==void 0&&t.length===1;n&&(e=be.get(t)),e===void 0&&((this.o=e=new CSSStyleSheet).replaceSync(this.cssText),n&&be.set(t,e))}return e}toString(){return this.cssText}},$e=i=>new C(typeof i=="string"?i:i+"",void 0,ee),te=(i,...e)=>{let t=i.length===1?i[0]:e.reduce((n,s,r)=>n+(a=>{if(a._$cssResult$===!0)return a.cssText;if(typeof a=="number")return a;throw Error("Value passed to 'css' function must be a 'css' function result: "+a+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(s)+i[r+1],i[0]);return new C(t,i,ee)},ve=(i,e)=>{if(B)i.adoptedStyleSheets=e.map(t=>t instanceof CSSStyleSheet?t:t.styleSheet);else for(let t of e){let n=document.createElement("style"),s=I.litNonce;s!==void 0&&n.setAttribute("nonce",s),n.textContent=t.cssText,i.appendChild(n)}},ne=B?i=>i:i=>i instanceof CSSStyleSheet?(e=>{let t="";for(let n of e.cssRules)t+=n.cssText;return $e(t)})(i):i;var{is:Fe,defineProperty:Ze,getOwnPropertyDescriptor:Ge,getOwnPropertyNames:Ye,getOwnPropertySymbols:Je,getPrototypeOf:Qe}=Object,W=globalThis,ye=W.trustedTypes,Xe=ye?ye.emptyScript:"",et=W.reactiveElementPolyfillSupport,P=(i,e)=>i,ie={toAttribute(i,e){switch(e){case Boolean:i=i?Xe:null;break;case Object:case Array:i=i==null?i:JSON.stringify(i)}return i},fromAttribute(i,e){let t=i;switch(e){case Boolean:t=i!==null;break;case Number:t=i===null?null:Number(i);break;case Object:case Array:try{t=JSON.parse(i)}catch{t=null}}return t}},xe=(i,e)=>!Fe(i,e),we={attribute:!0,type:String,converter:ie,reflect:!1,useDefault:!1,hasChanged:xe};Symbol.metadata??=Symbol("metadata"),W.litPropertyMetadata??=new WeakMap;var b=class extends HTMLElement{static addInitializer(e){this._$Ei(),(this.l??=[]).push(e)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(e,t=we){if(t.state&&(t.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(e)&&((t=Object.create(t)).wrapped=!0),this.elementProperties.set(e,t),!t.noAccessor){let n=Symbol(),s=this.getPropertyDescriptor(e,n,t);s!==void 0&&Ze(this.prototype,e,s)}}static getPropertyDescriptor(e,t,n){let{get:s,set:r}=Ge(this.prototype,e)??{get(){return this[t]},set(a){this[t]=a}};return{get:s,set(a){let l=s?.call(this);r?.call(this,a),this.requestUpdate(e,l,n)},configurable:!0,enumerable:!0}}static getPropertyOptions(e){return this.elementProperties.get(e)??we}static _$Ei(){if(this.hasOwnProperty(P("elementProperties")))return;let e=Qe(this);e.finalize(),e.l!==void 0&&(this.l=[...e.l]),this.elementProperties=new Map(e.elementProperties)}static finalize(){if(this.hasOwnProperty(P("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(P("properties"))){let t=this.properties,n=[...Ye(t),...Je(t)];for(let s of n)this.createProperty(s,t[s])}let e=this[Symbol.metadata];if(e!==null){let t=litPropertyMetadata.get(e);if(t!==void 0)for(let[n,s]of t)this.elementProperties.set(n,s)}this._$Eh=new Map;for(let[t,n]of this.elementProperties){let s=this._$Eu(t,n);s!==void 0&&this._$Eh.set(s,t)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(e){let t=[];if(Array.isArray(e)){let n=new Set(e.flat(1/0).reverse());for(let s of n)t.unshift(ne(s))}else e!==void 0&&t.push(ne(e));return t}static _$Eu(e,t){let n=t.attribute;return n===!1?void 0:typeof n=="string"?n:typeof e=="string"?e.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(e=>this.enableUpdating=e),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(e=>e(this))}addController(e){(this._$EO??=new Set).add(e),this.renderRoot!==void 0&&this.isConnected&&e.hostConnected?.()}removeController(e){this._$EO?.delete(e)}_$E_(){let e=new Map,t=this.constructor.elementProperties;for(let n of t.keys())this.hasOwnProperty(n)&&(e.set(n,this[n]),delete this[n]);e.size>0&&(this._$Ep=e)}createRenderRoot(){let e=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return ve(e,this.constructor.elementStyles),e}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(e=>e.hostConnected?.())}enableUpdating(e){}disconnectedCallback(){this._$EO?.forEach(e=>e.hostDisconnected?.())}attributeChangedCallback(e,t,n){this._$AK(e,n)}_$ET(e,t){let n=this.constructor.elementProperties.get(e),s=this.constructor._$Eu(e,n);if(s!==void 0&&n.reflect===!0){let r=(n.converter?.toAttribute!==void 0?n.converter:ie).toAttribute(t,n.type);this._$Em=e,r==null?this.removeAttribute(s):this.setAttribute(s,r),this._$Em=null}}_$AK(e,t){let n=this.constructor,s=n._$Eh.get(e);if(s!==void 0&&this._$Em!==s){let r=n.getPropertyOptions(s),a=typeof r.converter=="function"?{fromAttribute:r.converter}:r.converter?.fromAttribute!==void 0?r.converter:ie;this._$Em=s;let l=a.fromAttribute(t,r.type);this[s]=l??this._$Ej?.get(s)??l,this._$Em=null}}requestUpdate(e,t,n,s=!1,r){if(e!==void 0){let a=this.constructor;if(s===!1&&(r=this[e]),n??=a.getPropertyOptions(e),!((n.hasChanged??xe)(r,t)||n.useDefault&&n.reflect&&r===this._$Ej?.get(e)&&!this.hasAttribute(a._$Eu(e,n))))return;this.C(e,t,n)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(e,t,{useDefault:n,reflect:s,wrapped:r},a){n&&!(this._$Ej??=new Map).has(e)&&(this._$Ej.set(e,a??t??this[e]),r!==!0||a!==void 0)||(this._$AL.has(e)||(this.hasUpdated||n||(t=void 0),this._$AL.set(e,t)),s===!0&&this._$Em!==e&&(this._$Eq??=new Set).add(e))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(t){Promise.reject(t)}let e=this.scheduleUpdate();return e!=null&&await e,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[s,r]of this._$Ep)this[s]=r;this._$Ep=void 0}let n=this.constructor.elementProperties;if(n.size>0)for(let[s,r]of n){let{wrapped:a}=r,l=this[s];a!==!0||this._$AL.has(s)||l===void 0||this.C(s,void 0,r,l)}}let e=!1,t=this._$AL;try{e=this.shouldUpdate(t),e?(this.willUpdate(t),this._$EO?.forEach(n=>n.hostUpdate?.()),this.update(t)):this._$EM()}catch(n){throw e=!1,this._$EM(),n}e&&this._$AE(t)}willUpdate(e){}_$AE(e){this._$EO?.forEach(t=>t.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(e)),this.updated(e)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(e){return!0}update(e){this._$Eq&&=this._$Eq.forEach(t=>this._$ET(t,this[t])),this._$EM()}updated(e){}firstUpdated(e){}};b.elementStyles=[],b.shadowRootOptions={mode:"open"},b[P("elementProperties")]=new Map,b[P("finalized")]=new Map,et?.({ReactiveElement:b}),(W.reactiveElementVersions??=[]).push("2.1.2");var re=globalThis,Ae=i=>i,V=re.trustedTypes,ke=V?V.createPolicy("lit-html",{createHTML:i=>i}):void 0,ae="$lit$",$=`lit$${Math.random().toFixed(9).slice(2)}$`,oe="?"+$,tt=`<${oe}>`,x=document,O=()=>x.createComment(""),z=i=>i===null||typeof i!="object"&&typeof i!="function",le=Array.isArray,Pe=i=>le(i)||typeof i?.[Symbol.iterator]=="function",se=`[ 	
\f\r]`,H=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,Te=/-->/g,Ee=/>/g,y=RegExp(`>|${se}(?:([^\\s"'>=/]+)(${se}*=${se}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),Se=/'/g,Re=/"/g,He=/^(?:script|style|textarea|title)$/i,ce=i=>(e,...t)=>({_$litType$:i,strings:e,values:t}),p=ce(1),bt=ce(2),$t=ce(3),f=Symbol.for("lit-noChange"),u=Symbol.for("lit-nothing"),Ce=new WeakMap,w=x.createTreeWalker(x,129);function Oe(i,e){if(!le(i)||!i.hasOwnProperty("raw"))throw Error("invalid template strings array");return ke!==void 0?ke.createHTML(e):e}var ze=(i,e)=>{let t=i.length-1,n=[],s,r=e===2?"<svg>":e===3?"<math>":"",a=H;for(let l=0;l<t;l++){let o=i[l],c,g,d=-1,h=0;for(;h<o.length&&(a.lastIndex=h,g=a.exec(o),g!==null);)h=a.lastIndex,a===H?g[1]==="!--"?a=Te:g[1]!==void 0?a=Ee:g[2]!==void 0?(He.test(g[2])&&(s=RegExp("</"+g[2],"g")),a=y):g[3]!==void 0&&(a=y):a===y?g[0]===">"?(a=s??H,d=-1):g[1]===void 0?d=-2:(d=a.lastIndex-g[2].length,c=g[1],a=g[3]===void 0?y:g[3]==='"'?Re:Se):a===Re||a===Se?a=y:a===Te||a===Ee?a=H:(a=y,s=void 0);let m=a===y&&i[l+1].startsWith("/>")?" ":"";r+=a===H?o+tt:d>=0?(n.push(c),o.slice(0,d)+ae+o.slice(d)+$+m):o+$+(d===-2?l:m)}return[Oe(i,r+(i[t]||"<?>")+(e===2?"</svg>":e===3?"</math>":"")),n]},U=class i{constructor({strings:e,_$litType$:t},n){let s;this.parts=[];let r=0,a=0,l=e.length-1,o=this.parts,[c,g]=ze(e,t);if(this.el=i.createElement(c,n),w.currentNode=this.el.content,t===2||t===3){let d=this.el.content.firstChild;d.replaceWith(...d.childNodes)}for(;(s=w.nextNode())!==null&&o.length<l;){if(s.nodeType===1){if(s.hasAttributes())for(let d of s.getAttributeNames())if(d.endsWith(ae)){let h=g[a++],m=s.getAttribute(d).split($),j=/([.?@])?(.*)/.exec(h);o.push({type:1,index:r,name:j[2],strings:m,ctor:j[1]==="."?K:j[1]==="?"?F:j[1]==="@"?Z:k}),s.removeAttribute(d)}else d.startsWith($)&&(o.push({type:6,index:r}),s.removeAttribute(d));if(He.test(s.tagName)){let d=s.textContent.split($),h=d.length-1;if(h>0){s.textContent=V?V.emptyScript:"";for(let m=0;m<h;m++)s.append(d[m],O()),w.nextNode(),o.push({type:2,index:++r});s.append(d[h],O())}}}else if(s.nodeType===8)if(s.data===oe)o.push({type:2,index:r});else{let d=-1;for(;(d=s.data.indexOf($,d+1))!==-1;)o.push({type:7,index:r}),d+=$.length-1}r++}}static createElement(e,t){let n=x.createElement("template");return n.innerHTML=e,n}};function A(i,e,t=i,n){if(e===f)return e;let s=n!==void 0?t._$Co?.[n]:t._$Cl,r=z(e)?void 0:e._$litDirective$;return s?.constructor!==r&&(s?._$AO?.(!1),r===void 0?s=void 0:(s=new r(i),s._$AT(i,t,n)),n!==void 0?(t._$Co??=[])[n]=s:t._$Cl=s),s!==void 0&&(e=A(i,s._$AS(i,e.values),s,n)),e}var q=class{constructor(e,t){this._$AV=[],this._$AN=void 0,this._$AD=e,this._$AM=t}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(e){let{el:{content:t},parts:n}=this._$AD,s=(e?.creationScope??x).importNode(t,!0);w.currentNode=s;let r=w.nextNode(),a=0,l=0,o=n[0];for(;o!==void 0;){if(a===o.index){let c;o.type===2?c=new S(r,r.nextSibling,this,e):o.type===1?c=new o.ctor(r,o.name,o.strings,this,e):o.type===6&&(c=new G(r,this,e)),this._$AV.push(c),o=n[++l]}a!==o?.index&&(r=w.nextNode(),a++)}return w.currentNode=x,s}p(e){let t=0;for(let n of this._$AV)n!==void 0&&(n.strings!==void 0?(n._$AI(e,n,t),t+=n.strings.length-2):n._$AI(e[t])),t++}},S=class i{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(e,t,n,s){this.type=2,this._$AH=u,this._$AN=void 0,this._$AA=e,this._$AB=t,this._$AM=n,this.options=s,this._$Cv=s?.isConnected??!0}get parentNode(){let e=this._$AA.parentNode,t=this._$AM;return t!==void 0&&e?.nodeType===11&&(e=t.parentNode),e}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(e,t=this){e=A(this,e,t),z(e)?e===u||e==null||e===""?(this._$AH!==u&&this._$AR(),this._$AH=u):e!==this._$AH&&e!==f&&this._(e):e._$litType$!==void 0?this.$(e):e.nodeType!==void 0?this.T(e):Pe(e)?this.k(e):this._(e)}O(e){return this._$AA.parentNode.insertBefore(e,this._$AB)}T(e){this._$AH!==e&&(this._$AR(),this._$AH=this.O(e))}_(e){this._$AH!==u&&z(this._$AH)?this._$AA.nextSibling.data=e:this.T(x.createTextNode(e)),this._$AH=e}$(e){let{values:t,_$litType$:n}=e,s=typeof n=="number"?this._$AC(e):(n.el===void 0&&(n.el=U.createElement(Oe(n.h,n.h[0]),this.options)),n);if(this._$AH?._$AD===s)this._$AH.p(t);else{let r=new q(s,this),a=r.u(this.options);r.p(t),this.T(a),this._$AH=r}}_$AC(e){let t=Ce.get(e.strings);return t===void 0&&Ce.set(e.strings,t=new U(e)),t}k(e){le(this._$AH)||(this._$AH=[],this._$AR());let t=this._$AH,n,s=0;for(let r of e)s===t.length?t.push(n=new i(this.O(O()),this.O(O()),this,this.options)):n=t[s],n._$AI(r),s++;s<t.length&&(this._$AR(n&&n._$AB.nextSibling,s),t.length=s)}_$AR(e=this._$AA.nextSibling,t){for(this._$AP?.(!1,!0,t);e!==this._$AB;){let n=Ae(e).nextSibling;Ae(e).remove(),e=n}}setConnected(e){this._$AM===void 0&&(this._$Cv=e,this._$AP?.(e))}},k=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(e,t,n,s,r){this.type=1,this._$AH=u,this._$AN=void 0,this.element=e,this.name=t,this._$AM=s,this.options=r,n.length>2||n[0]!==""||n[1]!==""?(this._$AH=Array(n.length-1).fill(new String),this.strings=n):this._$AH=u}_$AI(e,t=this,n,s){let r=this.strings,a=!1;if(r===void 0)e=A(this,e,t,0),a=!z(e)||e!==this._$AH&&e!==f,a&&(this._$AH=e);else{let l=e,o,c;for(e=r[0],o=0;o<r.length-1;o++)c=A(this,l[n+o],t,o),c===f&&(c=this._$AH[o]),a||=!z(c)||c!==this._$AH[o],c===u?e=u:e!==u&&(e+=(c??"")+r[o+1]),this._$AH[o]=c}a&&!s&&this.j(e)}j(e){e===u?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,e??"")}},K=class extends k{constructor(){super(...arguments),this.type=3}j(e){this.element[this.name]=e===u?void 0:e}},F=class extends k{constructor(){super(...arguments),this.type=4}j(e){this.element.toggleAttribute(this.name,!!e&&e!==u)}},Z=class extends k{constructor(e,t,n,s,r){super(e,t,n,s,r),this.type=5}_$AI(e,t=this){if((e=A(this,e,t,0)??u)===f)return;let n=this._$AH,s=e===u&&n!==u||e.capture!==n.capture||e.once!==n.once||e.passive!==n.passive,r=e!==u&&(n===u||s);s&&this.element.removeEventListener(this.name,this,n),r&&this.element.addEventListener(this.name,this,e),this._$AH=e}handleEvent(e){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,e):this._$AH.handleEvent(e)}},G=class{constructor(e,t,n){this.element=e,this.type=6,this._$AN=void 0,this._$AM=t,this.options=n}get _$AU(){return this._$AM._$AU}_$AI(e){A(this,e)}},Ue={M:ae,P:$,A:oe,C:1,L:ze,R:q,D:Pe,V:A,I:S,H:k,N:F,U:Z,B:K,F:G},nt=re.litHtmlPolyfillSupport;nt?.(U,S),(re.litHtmlVersions??=[]).push("3.3.3");var Le=(i,e,t)=>{let n=t?.renderBefore??e,s=n._$litPart$;if(s===void 0){let r=t?.renderBefore??null;n._$litPart$=s=new S(e.insertBefore(O(),r),r,void 0,t??{})}return s._$AI(i),s};var ue=globalThis,v=class extends b{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let e=super.createRenderRoot();return this.renderOptions.renderBefore??=e.firstChild,e}update(e){let t=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(e),this._$Do=Le(t,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return f}};v._$litElement$=!0,v.finalized=!0,ue.litElementHydrateSupport?.({LitElement:v});var it=ue.litElementPolyfillSupport;it?.({LitElement:v});(ue.litElementVersions??=[]).push("4.2.2");var T={ATTRIBUTE:1,CHILD:2,PROPERTY:3,BOOLEAN_ATTRIBUTE:4,EVENT:5,ELEMENT:6},Me=i=>(...e)=>({_$litDirective$:i,values:e}),Y=class{constructor(e){}get _$AU(){return this._$AM._$AU}_$AT(e,t,n){this._$Ct=e,this._$AM=t,this._$Ci=n}_$AS(e,t){return this.update(e,t)}update(e,t){return this.render(...t)}};var{I:zt}=Ue;var Ne=i=>i.strings===void 0;var st={},De=(i,e=st)=>i._$AH=e;var de=Me(class extends Y{constructor(i){if(super(i),i.type!==T.PROPERTY&&i.type!==T.ATTRIBUTE&&i.type!==T.BOOLEAN_ATTRIBUTE)throw Error("The `live` directive is not allowed on child or event bindings");if(!Ne(i))throw Error("`live` bindings can only contain a single expression")}render(i){return i}update(i,[e]){if(e===f||e===u)return e;let t=i.element,n=i.name;if(i.type===T.PROPERTY){if(e===t[n])return f}else if(i.type===T.BOOLEAN_ATTRIBUTE){if(!!e===t.hasAttribute(n))return f}else if(i.type===T.ATTRIBUTE&&t.getAttribute(n)===e+"")return f;return De(i),e}});var M="homewake",D=new Set(["unknown","unavailable"]),rt={Person:"person",Raum:"raum"};function je(i){let e=new Map;for(let n of Object.values(i.entities)){if(!n||n.platform!==M||!n.device_id||!n.translation_key)continue;let s=e.get(n.device_id)??{};s[n.translation_key]=n.entity_id,e.set(n.device_id,s)}let t=[];for(let[n,s]of e){let r=i.devices[n],a=rt[r?.model??""],l=r?.identifiers?.find(([c])=>c===M)?.[1];if(!r||!a||!l)continue;let o=r.name_by_user||r.name||l;t.push({id:l,geraetId:n,typ:a,name:o,entities:s})}return t.sort((n,s)=>(n.typ===s.typ?0:n.typ==="person"?-1:1)||n.name.localeCompare(s.name,i.locale.language))}function _(i,e,t){let n=e.entities[t];return n&&i.states[n]||null}function N(i,e,t){let n=_(i,e,t);return!n||D.has(n.state)?null:n.state==="on"}function fe(i){if(typeof i!="string"||D.has(i))return null;let e=new Date(i);return Number.isNaN(e.getTime())?null:e}function R(i,e,t){return fe(_(i,e,t)?.state)}function Ie(i,e){return!e||D.has(e.state)?null:i.formatEntityState?.(e)??e.state}function pe(i,e,t){let n=e?.attributes[t];return!e||n===void 0||n===null?null:i.formatEntityAttributeValue?.(e,t)??String(n)}function L(i,e,t,n=null){return e?[{art:i,zeit:e,vergangen:e.getTime()<=t.getTime(),naechster:n!==null&&e.getTime()===n.getTime()}]:[]}function J(i,e){let t=i?.attributes[e];return typeof t=="boolean"?t:null}function E(i,e,t){let n=_(i,e,t);return n!==null&&n.state!=="unavailable"}function he(i,e,t){return{entity:e.entities[t]??null,an:N(i,e,t),bedienbar:E(i,e,t)}}function at(i,e,t){let n=_(i,e,t);return{entity:e.entities[t]??null,wert:n&&!D.has(n.state)?n.state.slice(0,5):null,bedienbar:E(i,e,t)}}function ge(i,e,t){let n=_(i,e,t),s=n&&!D.has(n.state)?n.state:null,r=n?.attributes.options,a=Array.isArray(r)?r.filter(o=>typeof o=="string"):[];s!==null&&!a.includes(s)&&a.push(s);let l=o=>(n&&i.formatEntityState?.(n,o))??o;return{entity:e.entities[t]??null,wert:s,text:Ie(i,n),optionen:a.map(o=>({wert:o,text:l(o)})),bedienbar:E(i,e,t)}}function Be(i,e,t,n){let s=_(i,e,"status"),r=h=>fe(s?.attributes[h]),a=R(i,e,"naechster_wecker"),l=h=>{let m=r(`tagesbeginn_${h}`);return{datum:m,status:pe(i,s,`status_${h}`),grund:pe(i,s,`grund_${h}`),ereignisse:[...L("wecker",m,n,a),...L("ende",r(`tagesende_${h}`),n)],licht:J(s,`licht_${h}`),radio:J(s,`radio_${h}`)}},o=_(i,e,"raum"),c=Ie(i,o),g=o?.attributes.raum_id,d=t.find(h=>h.typ==="raum"&&h.id===g);return{typ:"person",name:e.name,verfuegbar:E(i,e,"status"),wach:N(i,e,"wach"),raum:c===null?null:{name:c,id:d?d.id:null},raumAuswahl:ge(i,e,"raum"),tage:[l("heute"),l("morgen")],ausnahme:{schalter:he(i,e,"ausnahme"),zeit:at(i,e,"ausnahme_zeit")},profile:["zeitplan","standard","ausnahme"].map(h=>({profil:h,licht:he(i,e,`licht_${h}`),radio:he(i,e,`radio_${h}`)})),favorit:ge(i,e,"favorit")}}function We(i,e,t,n){let s=[R(i,e,"weckzeit"),R(i,e,"weckzeit_morgen")],r=s.find(c=>c!==null&&c.getTime()>n.getTime())??null,a=(c,g)=>{let d=R(i,e,`tagesbeginn${c}`),h=_(i,e,`weckzeit${c}`);return{datum:g??d,status:null,grund:null,ereignisse:[...L("wecker",g,n,r),...L("beginn",d,n),...L("ende",R(i,e,`tagesende${c}`),n)],licht:J(h,"licht_geplant"),radio:J(h,"radio_geplant")}},l=_(i,e,"weckzeit"),o=t.filter(c=>c.typ==="person"&&_(i,c,"raum")?.attributes.raum_id===e.id).map(c=>({name:c.name,id:c.id}));return{typ:"raum",name:e.name,verfuegbar:E(i,e,"weckzeit"),wach:N(i,e,"wach"),tag:N(i,e,"tag"),quelle:pe(i,l,"quelle"),personen:o,favorit:e.entities.standard_favorit?ge(i,e,"standard_favorit"):null,tage:[a("",s[0]??null),a("_morgen",s[1]??null)],tasten:ot(i,e,n)}}function ot(i,e,t){let n=N(i,e,"tag"),s=R(i,e,"tagesende"),r=s!==null&&s.getTime()<=t.getTime(),a=(l,o)=>({entity:e.entities[l]??null,bedienbar:o&&E(i,e,l)});return{beginnen:a("tag_beginnen",n===!1&&!r),beenden:a("tag_beenden",n===!0)}}function Ve(i,e){let t=[];for(let n of e){if(n.typ!=="raum")continue;let s=fe(_(i,n,"wach")?.attributes.wecken_bis);if(s){let r=n.entities.wecken_beenden,a=r?{entity:r,bedienbar:E(i,n,"wecken_beenden")}:null;t.push({raum:{name:n.name,id:n.id},bis:s,taste:a})}}return t.sort((n,s)=>n.bis.getTime()-s.bis.getTime())}var lt={wach:"wach",schlaeft:"schl\xE4ft",tag:"Tag",nacht:"Nacht",heute:"Heute",morgen:"Morgen",wecker:"Wecker",beginn:"Tagesbeginn",ende:"Tagesende",raum:"Raum",ausnahme:"Ausnahme",an:"an",aus:"aus",licht:"Licht",radio:"Radio",zeitplan:"Zeitplan",standard:"Frei",favorit:"Radio-Favorit",standard_favorit:"Standard-Favorit",quelle:"Quelle",personen:"Personen",niemand:"niemand",weckt_bis:"weckt bis",einstellungen:"Einstellungen in Home Assistant",auswahl:"Person oder Raum",leer:"Keine Personen oder R\xE4ume von HomeWake gefunden.",nicht_verfuegbar:"nicht verf\xFCgbar",wecken_beenden:"Wecken beenden",tag_beginnen:"Tag beginnen",tag_beenden:"Tag beenden",zum_raum:"Zum Raum",ausnahme_zeit:"Uhrzeit der Ausnahme",fehler:"Aktion fehlgeschlagen",schliessen:"Schlie\xDFen",editor_objekt:"Zuerst zeigen",editor_objekt_hilfe:"Person oder Raum, den die Karte beim Laden zeigt; leer = die erste Person",wach_titel:"Wach/Schl\xE4ft",licht_beim_wecken:"Licht beim Wecken",radio_beim_wecken:"Radio beim Wecken"},qe={wach:"awake",schlaeft:"asleep",tag:"Day",nacht:"Night",heute:"Today",morgen:"Tomorrow",wecker:"Alarm",beginn:"Start of day",ende:"End of day",raum:"Room",ausnahme:"Exception",an:"on",aus:"off",licht:"Light",radio:"Radio",zeitplan:"Schedule",standard:"Day off",favorit:"Radio favorite",standard_favorit:"Default favorite",quelle:"Source",personen:"Persons",niemand:"nobody",weckt_bis:"waking until",einstellungen:"Settings in Home Assistant",auswahl:"Person or room",leer:"No HomeWake persons or rooms found.",nicht_verfuegbar:"unavailable",wecken_beenden:"Stop alarm",tag_beginnen:"Start day",tag_beenden:"End day",zum_raum:"Go to room",ausnahme_zeit:"Exception time",fehler:"Action failed",schliessen:"Close",editor_objekt:"Show first",editor_objekt_hilfe:"Person or room shown when the card loads; empty = the first person",wach_titel:"Awake/Asleep",licht_beim_wecken:"Light when waking up",radio_beim_wecken:"Radio when waking up"},ct={de:lt,en:qe};function Q(i){return ct[i.split("-")[0]??""]??qe}function me(i,e,t){return new Intl.DateTimeFormat(e,{hour:"2-digit",minute:"2-digit",hourCycle:"h23",timeZone:t}).format(i)}function Ke(i,e,t){return new Intl.DateTimeFormat(e,{weekday:"long",day:"2-digit",month:"2-digit",timeZone:t}).format(i)}var ut="/config/integrations/integration/homewake",dt=6e4;function ht(i){history.pushState(null,"",i),window.dispatchEvent(new CustomEvent("location-changed",{detail:{replace:!1}}))}function pt(i){if(typeof i=="string")return i;let e=i?.message;return typeof e=="string"?e:""}var _e=class extends v{constructor(){super();this._gezeigt=null;this._auswahl=null,this._fehler=null,this._laeuft=new Set}static{this.properties={hass:{attribute:!1},_config:{state:!0},_auswahl:{state:!0},_fehler:{state:!0},_laeuft:{state:!0}}}static getStubConfig(){return{}}static getConfigForm(){let t=()=>Q(document.documentElement.lang||"en");return{schema:[{name:"objekt",selector:{device:{filter:[{integration:M,model:"Person"},{integration:M,model:"Raum"}]}}}],computeLabel:n=>n.name==="objekt"?t().editor_objekt:n.name,computeHelper:n=>n.name==="objekt"?t().editor_objekt_hilfe:""}}setConfig(t){this._config=t,this._auswahl=null}getCardSize(){return 6}connectedCallback(){super.connectedCallback(),this._takt=setInterval(()=>this.requestUpdate(),dt)}disconnectedCallback(){super.disconnectedCallback(),clearInterval(this._takt),this._takt=void 0}_aktiv(t){let n=this._auswahl??this._config?.objekt;return t.find(s=>s.id===n||s.geraetId===n||s.name===n)??t[0]}_waehle(t){t!==null&&(this._auswahl=t)}async _aktion(t,n,s,r={}){if(!this._laeuft.has(s)){this._laeuft=new Set([...this._laeuft,s]);try{if(!this.hass?.callService)throw"";await this.hass.callService(t,n,r,{entity_id:s},!1),this._fehler=null}catch(a){this._fehler=pt(a)}finally{let a=new Set(this._laeuft);a.delete(s),this._laeuft=a}}}_gesperrt(t){return!t.bedienbar||t.entity===null}_beschaeftigt(t){return t!==null&&this._laeuft.has(t)?"true":"false"}_umschalten(t){t.entity&&this._aktion("switch",t.an?"turn_off":"turn_on",t.entity)}render(){let t=this.hass;if(!t)return u;let n=Q(t.locale.language),s=je(t),r=this._aktiv(s);if(this._gezeigt=r?.id??null,!r)return p`<ha-card><div class="leer">${n.leer}</div></ha-card>`;let a=new Date,l=r.typ==="person"?Be(t,r,s,a):We(t,r,s,a);return p`<ha-card>
      ${this._laufend(Ve(t,s),t,n)} ${this._fehlerZeile(n)}
      <div class="kopf">
        <select
          class="name"
          aria-label=${n.auswahl}
          @change=${o=>this._waehle(o.target.value)}
        >
          ${s.map(o=>p`<option value=${o.id}>${o.name}</option>`)}
        </select>
        <span class="pille ${l.wach?"an":""}"
          >${l.wach===null?"\u2013":l.wach?n.wach:n.schlaeft}</span
        >
        <button
          class="zahnrad"
          title=${n.einstellungen}
          aria-label=${n.einstellungen}
          @click=${()=>ht(ut)}
        >
          <ha-icon icon="mdi:cog"></ha-icon>
        </button>
      </div>
      ${l.verfuegbar?u:p`<div class="hinweis">${n.nicht_verfuegbar}</div>`}
      <div class="tage">
        ${this._tag(l.tage[0],n.heute,t)} ${this._tag(l.tage[1],n.morgen,t)}
      </div>
      ${l.typ==="person"?this._person(l,n):this._raum(l,n)}
    </ha-card>`}updated(){let t=this.renderRoot.querySelector("select.name");t&&this._gezeigt!==null&&(t.value=this._gezeigt)}_laufend(t,n,s){if(t.length===0)return u;let r=a=>me(a,n.locale.language,n.config.time_zone);return p`<div class="laufend">
      ${t.map(a=>p`<div class="zeile">
          <ha-icon icon="mdi:alarm"></ha-icon>
          <button class="raumname" @click=${()=>this._waehle(a.raum.id)}>
            ${a.raum.name}
          </button>
          <span class="bis">${s.weckt_bis} ${r(a.bis)}</span>
          ${this._beenden(a.taste,s)}
        </div>`)}
    </div>`}_beenden(t,n){return t===null?u:p`<button
      class="beenden"
      ?disabled=${!t.bedienbar}
      aria-busy=${this._beschaeftigt(t.entity)}
      @click=${()=>this._aktion("button","press",t.entity)}
    >
      <ha-icon icon="mdi:alarm-off"></ha-icon>${n.wecken_beenden}
    </button>`}_fehlerZeile(t){return this._fehler===null?u:p`<div class="fehler" role="alert">
      <ha-icon icon="mdi:alert-circle"></ha-icon>
      <span>${t.fehler}${this._fehler?`: ${this._fehler}`:""}</span>
      <button
        title=${t.schliessen}
        aria-label=${t.schliessen}
        @click=${()=>{this._fehler=null}}
      >
        ✕
      </button>
    </div>`}_tag(t,n,s){let r=Q(s.locale.language),a=s.locale.language,l=s.config.time_zone;return p`<div class="tag">
      <div class="tagkopf">
        <span class="wann">${n}</span>
        <span class="datum">${t.datum?Ke(t.datum,a,l):""}</span>
        ${t.status?p`<span class="status">${t.status}${t.grund?` \xB7 ${t.grund}`:""}</span>`:u}
      </div>
      ${t.ereignisse.map(o=>p`<div
          class="ereignis ${o.vergangen?"vergangen":""} ${o.naechster?"naechster":""}"
        >
          <span>${r[o.art]}</span>
          <span class="rechts"
            >${o.art==="wecker"?this._symbole(t,r):u}${me(o.zeit,a,l)}</span
          >
        </div>`)}
    </div>`}_symbole(t,n){let s=(r,a)=>p`<ha-icon
        class="symbol"
        icon=${r}
        role="img"
        title=${a}
        aria-label=${a}
      ></ha-icon>`;return[...t.licht?[s("mdi:lightbulb-on-outline",n.licht_beim_wecken)]:[],...t.radio?[s("mdi:radio",n.radio_beim_wecken)]:[]]}_verweis(t,n){return n===null?p`<span>${t}</span>`:p`<button class="verweis" @click=${()=>this._waehle(n)}>${t}</button>`}_knopf(t,n,s,r){let a=t.an===null?"unbekannt":t.an?"an":"aus",l=t.an===null?"\u2013":t.an?r.an:r.aus;return p`<button
      class="knopf ${a}"
      title="${n}: ${l}"
      aria-label="${n} ${s}"
      aria-pressed=${t.an===null?"mixed":t.an?"true":"false"}
      aria-busy=${this._beschaeftigt(t.entity)}
      ?disabled=${this._gesperrt(t)}
      @click=${()=>this._umschalten(t)}
    >
      ${n}
    </button>`}_schalter(t,n,s){let r=t.an===null?"\u2013":t.an?s.an:s.aus;return p`<button
      class="schalter ${t.an?"an":""}"
      role="switch"
      aria-checked=${t.an?"true":"false"}
      aria-label=${n}
      title="${n}: ${r}"
      aria-busy=${this._beschaeftigt(t.entity)}
      ?disabled=${this._gesperrt(t)}
      @click=${()=>this._umschalten(t)}
    >
      <span class="griff"></span>
    </button>`}_uhrzeit(t,n){let s=a=>{a.value=t.wert??""},r=async a=>{let l=a.target,o=l.value;if(!o||o===t.wert||t.entity===null){s(l);return}await this._aktion("time","set_value",t.entity,{time:`${o}:00`}),this._fehler!==null&&s(l)};return p`<input
      type="time"
      aria-label=${n}
      .value=${t.wert??""}
      aria-busy=${this._beschaeftigt(t.entity)}
      ?disabled=${this._gesperrt(t)}
      @blur=${r}
      @keydown=${a=>{a.key==="Enter"&&a.target.blur()}}
    />`}_liste(t,n){let s=r=>{let a=r.target.value;a===t.wert||t.entity===null||this._aktion("select","select_option",t.entity,{option:a})};return p`<select
      class="liste"
      aria-label=${n}
      aria-busy=${this._beschaeftigt(t.entity)}
      ?disabled=${this._gesperrt(t)}
      @change=${s}
    >
      ${t.wert===null?p`<option value="" disabled .selected=${de(!0)}>–</option>`:u}
      ${t.optionen.map(r=>p`<option value=${r.wert} .selected=${de(r.wert===t.wert)}>${r.text}</option>`)}
    </select>`}_person(t,n){let s=t.raum?.id?t.raum:null;return p`<div class="werte">
      <div class="raum">
        <span class="label">${n.raum}</span>
        ${this._liste(t.raumAuswahl,n.raum)}
        ${s?p`<button
              class="verweis"
              title="${n.zum_raum} ${s.name}"
              aria-label="${n.zum_raum} ${s.name}"
              @click=${()=>this._waehle(s.id)}
            >
              <ha-icon icon="mdi:arrow-right"></ha-icon>
            </button>`:u}
      </div>
      <div class="ausnahme">
        <span class="label">${n.ausnahme}</span>
        ${this._schalter(t.ausnahme.schalter,n.ausnahme,n)}
        ${this._uhrzeit(t.ausnahme.zeit,n.ausnahme_zeit)}
      </div>
      ${t.profile.map(r=>p`<div class="profil">
          <span class="label">${n[r.profil]}</span>
          ${this._knopf(r.licht,n.licht,n[r.profil],n)}
          ${this._knopf(r.radio,n.radio,n[r.profil],n)}
        </div>`)}
      <div class="favorit">
        <span class="label">${n.favorit}</span>${this._liste(t.favorit,n.favorit)}
      </div>
    </div>`}_raum(t,n){return p`<div class="werte">
      <div class="wach">
        <span class="label">${n.wach_titel}</span>
        <span>${t.wach===null?"\u2013":t.wach?n.wach:n.schlaeft}</span>
      </div>
      <div>
        <span class="label">${n.tag}/${n.nacht}</span>
        <span>${t.tag===null?"\u2013":t.tag?n.tag:n.nacht}</span>
      </div>
      <div><span class="label">${n.quelle}</span><span>${t.quelle??"\u2013"}</span></div>
      <div class="personen">
        <span class="label">${n.personen}</span>
        ${t.personen.length===0?p`<span>${n.niemand}</span>`:t.personen.map(s=>this._verweis(s.name,s.id))}
      </div>
      ${t.favorit===null?u:p`<div class="favorit">
            <span class="label">${n.standard_favorit}</span>
            ${this._liste(t.favorit,n.standard_favorit)}
          </div>`}
      <div class="tag-tasten">
        ${this._taste(t.tasten.beginnen,"mdi:weather-sunset-up",n.tag_beginnen)}
        ${this._taste(t.tasten.beenden,"mdi:weather-sunset-down",n.tag_beenden)}
      </div>
    </div>`}_taste(t,n,s){if(t.entity===null)return u;let r=t.entity;return p`<button
      class="taste"
      aria-busy=${this._beschaeftigt(r)}
      ?disabled=${this._gesperrt(t)}
      @click=${()=>this._aktion("button","press",r)}
    >
      <ha-icon icon=${n}></ha-icon>${s}
    </button>`}static{this.styles=te`
    :host {
      display: block;
    }
    ha-card {
      /* Maßgeblich ist die Breite der Karte, nicht des Bildschirms (E62) */
      container-type: inline-size;
      padding: 10px 12px 12px;
    }
    button {
      font: inherit;
      color: inherit;
      background: none;
      border: none;
      padding: 0;
      cursor: pointer;
    }
    button:disabled {
      cursor: default;
    }
    .leer,
    .hinweis {
      color: var(--secondary-text-color);
    }
    /* Laufende Wecker: Balken mit Knopf „Wecken beenden“ (B3) */
    .laufend {
      display: flex;
      flex-direction: column;
      gap: 4px;
      margin-bottom: 8px;
    }
    .laufend .zeile {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 4px 8px;
      padding: 6px 6px 6px 10px;
      border-radius: 8px;
      background: var(--warning-color, #ffa600);
      color: var(--text-primary-color, #fff);
    }
    .laufend .raumname {
      font-weight: 600;
      text-decoration: underline;
    }
    .laufend .bis {
      flex: 1;
      white-space: nowrap;
    }
    .laufend .beenden {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      min-height: 36px;
      padding: 0 12px;
      border-radius: 18px;
      background: var(--card-background-color, #fff);
      color: var(--warning-color, #ffa600);
      font-weight: 700;
      margin-left: auto;
    }
    .laufend .beenden:disabled {
      opacity: 0.6;
    }
    .fehler {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 6px 10px;
      margin-bottom: 8px;
      border-radius: 8px;
      background: var(--error-color, #db4437);
      color: var(--text-primary-color, #fff);
    }
    .fehler span {
      flex: 1;
      min-width: 0;
      overflow-wrap: anywhere;
    }
    .fehler button {
      min-width: 32px;
      min-height: 32px;
    }
    .kopf {
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .kopf .name {
      flex: 1;
      min-width: 0;
      font: inherit;
      font-size: 1.2em;
      font-weight: 500;
      color: var(--primary-text-color);
      background: none;
      border: none;
      padding: 4px 0;
    }
    .pille {
      padding: 2px 10px;
      border-radius: 999px;
      font-size: 0.85em;
      background: var(--secondary-background-color, #e0e0e0);
      color: var(--secondary-text-color);
    }
    .pille.an {
      background: var(--primary-color);
      color: var(--text-primary-color, #fff);
    }
    .zahnrad {
      color: var(--secondary-text-color);
      min-width: 32px;
      min-height: 32px;
    }
    .tage {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      margin: 8px 0 10px;
    }
    @container (max-width: 280px) {
      .tage {
        grid-template-columns: 1fr;
      }
      /* Beschriftung über dem Element, damit Liste und Pfeil in eine Zeile passen */
      .werte .label {
        flex-basis: 100%;
      }
      .werte .liste {
        flex: 1 1 0;
      }
    }
    .tag {
      border: 1px solid var(--divider-color);
      border-radius: 8px;
      padding: 6px 8px;
      font-size: 0.9em;
      min-width: 0;
    }
    .tagkopf {
      display: flex;
      flex-wrap: wrap;
      gap: 0 6px;
      margin-bottom: 4px;
    }
    .wann {
      font-weight: 600;
    }
    .datum,
    .status {
      color: var(--secondary-text-color);
    }
    .status {
      flex-basis: 100%;
    }
    .ereignis {
      display: flex;
      justify-content: space-between;
      gap: 4px;
    }
    .ereignis span:first-child {
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .ereignis .rechts {
      display: inline-flex;
      align-items: center;
      gap: 2px;
      flex-shrink: 0;
    }
    .symbol {
      --mdc-icon-size: 16px;
      color: var(--secondary-text-color);
    }
    .ereignis.vergangen {
      opacity: 0.45;
    }
    .ereignis.naechster {
      font-weight: 700;
    }
    .werte > div {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 4px 8px;
      padding: 2px 0;
      min-height: 36px;
    }
    .label {
      min-width: 8em;
      color: var(--secondary-text-color);
    }
    /* Bedienelemente in HA-Farben (E74) */
    .liste,
    input[type="time"] {
      font: inherit;
      color: var(--primary-text-color);
      background: var(--secondary-background-color, #f0f0f0);
      border: 1px solid var(--divider-color);
      border-radius: 6px;
      min-height: 32px;
      padding: 0 6px;
      box-sizing: border-box;
    }
    .liste {
      flex: 1 1 8em;
      min-width: 0;
      max-width: 100%;
    }
    .liste:disabled,
    input[type="time"]:disabled,
    .knopf:disabled,
    .schalter:disabled,
    .taste:disabled {
      opacity: 0.4;
    }
    /* Tasten „Tag beginnen“/„Tag beenden“ (E107) */
    .werte > .tag-tasten {
      gap: 8px;
    }
    .taste {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      min-height: 36px;
      padding: 0 12px;
      border-radius: 18px;
      border: 1px solid var(--divider-color);
    }
    .knopf {
      min-height: 32px;
      min-width: 4.5em;
      padding: 0 10px;
      border-radius: 16px;
      border: 1px solid var(--divider-color);
    }
    .knopf.an {
      background: var(--primary-color);
      border-color: var(--primary-color);
      color: var(--text-primary-color, #fff);
      font-weight: 500;
    }
    .knopf.aus {
      color: var(--secondary-text-color);
      text-decoration: line-through;
    }
    .knopf.unbekannt {
      color: var(--secondary-text-color);
      font-style: italic;
    }
    .schalter {
      position: relative;
      width: 44px;
      height: 24px;
      border-radius: 12px;
      background: var(--switch-unchecked-track-color, #9e9e9e);
      flex: none;
    }
    .schalter .griff {
      position: absolute;
      top: 3px;
      left: 3px;
      width: 18px;
      height: 18px;
      border-radius: 50%;
      background: #fff;
      transition: left 0.15s;
    }
    .schalter.an {
      background: var(--primary-color);
    }
    .schalter.an .griff {
      left: 23px;
    }
    .verweis {
      color: var(--primary-color);
      text-decoration: underline;
    }
    .raum .verweis {
      min-width: 32px;
      min-height: 32px;
      text-decoration: none;
    }
  `}};customElements.get("homewake-card")||customElements.define("homewake-card",_e);var X=window;X.customCards=X.customCards??[];X.customCards.some(i=>i.type==="homewake-card")||X.customCards.push({type:"homewake-card",name:"HomeWake",description:"Weckzeiten einer Person oder eines Raums, heute und morgen, mit Bedienung",preview:!1});export{_e as HomeWakeCard};
